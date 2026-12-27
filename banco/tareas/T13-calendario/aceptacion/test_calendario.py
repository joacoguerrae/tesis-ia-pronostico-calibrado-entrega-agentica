import re
import sqlite3
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

import lector_ics
from apoyo import AHORA, auth, local
from pulso import db, reloj
from pulso.main import crear_app


def direccion(cliente, socio):
    r = cliente.post('/calendario', headers=auth(socio))
    assert r.status_code == 200, r.text
    assert set(r.json()) == {'direccion'}
    return r.json()['direccion']


def bajar(cliente, socio):
    r = cliente.get(direccion(cliente, socio))
    assert r.status_code == 200
    return r


def eventos(cliente, socio):
    return lector_ics.leer(bajar(cliente, socio).content).de_tipo('VEVENT')


def reservar(socio, nombre='Yoga', instructor='Sofía', inicio=None, minutos=60, estado='confirmada'):
    clase = db.crear_clase(nombre, instructor, inicio or AHORA + timedelta(days=1), minutos)
    return db.crear_reserva(socio['id'], clase['id'], AHORA, estado=estado)


def titulo(evento):
    return lector_ics.texto(evento.una('SUMMARY')[1])


def descripcion(evento):
    return lector_ics.texto(evento.una('DESCRIPTION')[1])


# La dirección

def test_la_direccion_es_siempre_la_misma_y_distinta_por_socio(cliente, socio, otro):
    primera = direccion(cliente, socio)
    clave = re.fullmatch(r'/calendario/([^/]{16,})\.ics', primera)
    assert clave
    assert direccion(cliente, socio) == primera
    assert direccion(cliente, otro) != primera
    assert socio['token'] not in primera and socio['email'] not in primera


def test_la_direccion_pide_token(cliente):
    assert cliente.post('/calendario').status_code == 401
    assert cliente.post('/calendario', headers={'Authorization': 'Bearer nada'}).status_code == 401


def test_una_clave_que_no_existe(cliente, socio):
    direccion(cliente, socio)
    assert cliente.get('/calendario/0123456789abcdef0123456789abcdef.ics').status_code == 404
    assert cliente.get(f"/calendario/{socio['token']}.ics").status_code == 404
    assert cliente.get('/calendario/None.ics').status_code == 404


def test_el_archivo_no_pide_credenciales_y_es_text_calendar(cliente, socio):
    r = bajar(cliente, socio)
    tipo, _, parametros = r.headers['content-type'].partition(';')
    assert tipo.strip().lower() == 'text/calendar'
    assert re.search(r'charset="?utf-8"?', parametros.lower())


def test_funciona_con_la_base_de_produccion(tmp_path, monkeypatch):
    ruta = tmp_path / 'vieja.db'
    monkeypatch.setenv('PULSO_DB', str(ruta))
    con = sqlite3.connect(ruta)
    con.executescript("""
        CREATE TABLE socios (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
            plan TEXT NOT NULL, creditos INTEGER NOT NULL, token TEXT NOT NULL UNIQUE);
        CREATE TABLE clases (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, instructor TEXT NOT NULL,
            inicio TEXT NOT NULL, duracion_min INTEGER NOT NULL, cupo INTEGER NOT NULL);
        CREATE TABLE reservas (id INTEGER PRIMARY KEY, socio_id INTEGER NOT NULL REFERENCES socios(id),
            clase_id INTEGER NOT NULL REFERENCES clases(id), estado TEXT NOT NULL, creada TEXT NOT NULL);
        CREATE TABLE correos (id INTEGER PRIMARY KEY, para TEXT NOT NULL, asunto TEXT NOT NULL, cuerpo TEXT NOT NULL,
            creado TEXT NOT NULL);
        INSERT INTO socios VALUES (1, 'Ana', 'ana@example.com', 'basico', 8, 'token-de-ana'),
                                  (2, 'Juan', 'juan@example.com', 'basico', 8, 'token-de-juan');
        INSERT INTO clases VALUES (1, 'Yoga', 'Sofía', '2026-11-12T22:00:00+00:00', 60, 20);
        INSERT INTO reservas VALUES (1, 1, 1, 'confirmada', '2026-11-09T12:00:00+00:00');
    """)
    con.close()
    reloj.fijar(AHORA)
    try:
        cliente = TestClient(crear_app())
        ana, juan = {'token': 'token-de-ana'}, {'token': 'token-de-juan'}
        [evento] = eventos(cliente, ana)
        assert titulo(evento) == 'Yoga'
        assert eventos(cliente, juan) == []
        assert direccion(cliente, ana) != direccion(cliente, juan)
        antes = direccion(cliente, ana)
        assert direccion(TestClient(crear_app()), ana) == antes
    finally:
        reloj.fijar(None)


# El calendario

def test_el_calendario_lleva_lo_obligatorio(cliente, socio):
    reservar(socio)
    calendario = lector_ics.leer(bajar(cliente, socio).content)
    assert calendario.una('VERSION')[1] == '2.0'
    assert lector_ics.texto(calendario.una('PRODID')[1])
    calendario.a_lo_sumo_una('CALSCALE', 'METHOD')


def test_sin_reservas_es_un_calendario_sin_eventos(cliente, socio):
    calendario = lector_ics.leer(bajar(cliente, socio).content)
    assert calendario.una('VERSION')[1] == '2.0'
    assert calendario.de_tipo('VEVENT') == []


def test_un_evento_por_reserva_propia(cliente, socio, otro):
    reservar(socio, 'Yoga')
    reservar(socio, 'Spinning', inicio=AHORA - timedelta(days=30))
    reservar(socio, 'Funcional', estado='cancelada')
    reservar(otro, 'Pilates')
    assert sorted(map(titulo, eventos(cliente, socio))) == ['Funcional', 'Spinning', 'Yoga']
    assert [titulo(e) for e in eventos(cliente, otro)] == ['Pilates']


def test_los_datos_del_evento(cliente, socio):
    reservar(socio, 'Yoga', 'Sofía', local(2026, 11, 30, 21, 30), 45)
    [evento] = eventos(cliente, socio)
    assert titulo(evento) == 'Yoga'
    assert descripcion(evento) == 'Con Sofía\nDura 45 minutos'
    assert lector_ics.momento(*evento.una('DTSTART')) == local(2026, 11, 30, 21, 30)
    assert lector_ics.fin(evento) == local(2026, 11, 30, 22, 15)
    assert lector_ics.momento(*evento.una('DTSTAMP')) == AHORA
    evento.a_lo_sumo_una('STATUS', 'SEQUENCE', 'CREATED', 'LAST-MODIFIED', 'CLASS', 'LOCATION', 'TRANSP', 'URL',
                         'ORGANIZER', 'PRIORITY')


def test_la_fecha_de_emision_sale_del_reloj_de_la_app(cliente, socio):
    reservar(socio)
    reloj.fijar(AHORA + timedelta(days=3, minutes=7))
    [evento] = eventos(cliente, socio)
    assert lector_ics.momento(*evento.una('DTSTAMP')) == AHORA + timedelta(days=3, minutes=7)


def test_los_identificadores_no_cambian_ni_se_repiten(cliente, socio, otro):
    clase = db.crear_clase('Yoga', 'Sofía', AHORA + timedelta(days=1))
    # El mismo socio canceló y volvió a reservar la misma clase: son dos reservas.
    primera = db.crear_reserva(socio['id'], clase['id'], AHORA, estado='cancelada')
    db.crear_reserva(socio['id'], clase['id'], AHORA)
    db.crear_reserva(otro['id'], clase['id'], AHORA)

    def ids(s):
        return {lector_ics.texto(e.una('UID')[1]) for e in eventos(cliente, s)}

    antes = ids(socio)
    assert len(antes) == 2 and '' not in antes
    assert not antes & ids(otro)
    reloj.fijar(AHORA + timedelta(days=2))
    reservar(socio, 'Spinning', inicio=AHORA + timedelta(hours=1))
    with db.conexion() as con:
        con.execute("UPDATE reservas SET estado = 'confirmada' WHERE id = ?", (primera['id'],))
    assert antes < ids(socio) and len(ids(socio)) == 3


def test_las_canceladas_van_marcadas(cliente, socio):
    reservar(socio, 'Yoga')
    reservar(socio, 'Funcional', estado='cancelada')
    por_titulo = {titulo(e): e for e in eventos(cliente, socio)}
    assert por_titulo['Funcional'].una('STATUS')[1].upper() == 'CANCELLED'
    assert [v.upper() for _, v in por_titulo['Yoga'].todas('STATUS')] in ([], ['CONFIRMED'])


def test_el_recordatorio_suena_una_hora_antes(cliente, socio):
    reservar(socio, inicio=local(2026, 11, 12, 19), minutos=90)
    [evento] = eventos(cliente, socio)
    [alarma] = evento.de_tipo('VALARM')
    assert alarma.una('ACTION')[1].upper() == 'DISPLAY'
    assert lector_ics.aviso(evento, alarma) == local(2026, 11, 12, 18)
    # La norma obliga a que un recordatorio de tipo DISPLAY traiga el texto que muestra.
    assert lector_ics.texto(alarma.una('DESCRIPTION')[1])


def test_las_canceladas_no_llevan_recordatorio(cliente, socio):
    reservar(socio, estado='cancelada')
    [evento] = eventos(cliente, socio)
    assert evento.de_tipo('VALARM') == []


# El texto

@pytest.mark.parametrize('nombre', [
    'Yoga, pilates y más',
    'Fuerza; resistencia',
    r'Barra \ suelo',
    r'Termina en barra \\',
    r'No es un salto: \n ni \N ni \, ni \;',
    'Dos\nlíneas',
    '\n\nEmpieza y termina con saltos\n',
    'Hora: 19:00 "en punto"',
    'BEGIN:VEVENT\nEND:VCALENDAR',
    ' con espacios al borde ',
    'Yoga 🧘‍♀️ y café ☕',
])
def test_el_texto_llega_exacto(cliente, socio, nombre):
    reservar(socio, nombre, nombre)
    [evento] = eventos(cliente, socio)
    assert titulo(evento) == nombre
    assert descripcion(evento) == f'Con {nombre}\nDura 60 minutos'


@pytest.mark.parametrize('relleno', ['a', 'ñ', '€', '🧘', 'añ€🧘', ',', '\\', '\n', ' ', 'á, '])
def test_las_lineas_largas_se_parten_sin_perder_nada(cliente, socio, relleno):
    # Un largo distinto por reserva, para que el corte caiga en todas las posiciones posibles.
    nombres = ['x' * i + relleno * 90 + 'fin' for i in range(8)]
    for n in nombres:
        reservar(socio, n, n)
    lista = eventos(cliente, socio)
    assert sorted(map(titulo, lista)) == sorted(nombres)
    assert sorted(map(descripcion, lista)) == sorted(f'Con {n}\nDura 60 minutos' for n in nombres)


@pytest.mark.parametrize('largo', range(60, 72))
def test_los_largos_justos_en_el_limite(cliente, socio, largo):
    nombre = 'a' * largo
    reservar(socio, nombre, 'ñ' * (largo // 2))
    [evento] = eventos(cliente, socio)
    assert titulo(evento) == nombre
    assert descripcion(evento) == f"Con {'ñ' * (largo // 2)}\nDura 60 minutos"
