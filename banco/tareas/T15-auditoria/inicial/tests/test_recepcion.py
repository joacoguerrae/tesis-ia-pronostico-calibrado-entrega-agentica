from datetime import timedelta

import pytest

from conftest import ADMIN, AHORA, auth
from pulso import db


@pytest.fixture
def yoga(cliente):
    return db.crear_clase('Yoga', 'Sofía', AHORA + timedelta(days=1))


@pytest.fixture
def reserva(socio, yoga):
    return db.crear_reserva(socio['id'], yoga['id'], AHORA)


def test_busca_socios_por_nombre_o_email(cliente, socio):
    db.crear_socio('Juan Gómez', 'juan@example.com', plan='libre')
    for filtros, nombres in [({}, ['Ana Pérez', 'Juan Gómez']), ({'q': 'ana'}, ['Ana Pérez']),
                             ({'q': 'juan@'}, ['Juan Gómez']), ({'plan': 'libre'}, ['Juan Gómez']),
                             ({'limite': 1}, ['Ana Pérez'])]:
        r = cliente.get('/recepcion/socios', params=filtros, headers=ADMIN)
        assert [s['nombre'] for s in r.json()] == nombres


def test_edita_la_ficha_y_deja_notas(cliente, socio):
    ruta = f"/recepcion/socios/{socio['id']}"
    r = cliente.patch(ruta, json={'creditos': 12, 'telefono': '099 123 456'}, headers=ADMIN)
    assert r.json() == {'id': socio['id'], 'nombre': 'Ana Pérez', 'email': 'ana@example.com', 'plan': 'basico',
                        'creditos': 12, 'telefono': '099 123 456', 'emergencia': ''}
    r = cliente.post(f'{ruta}/notas', json={'autor': 'Leo', 'texto': 'Lesión de rodilla'}, headers=ADMIN)
    assert r.status_code == 201
    assert [n['texto'] for n in cliente.get(ruta, headers=ADMIN).json()['notas']] == ['Lesión de rodilla']


def test_lista_y_ordena_reservas(cliente, socio, yoga, reserva):
    spinning = db.crear_clase('Spinning', 'Leo', AHORA + timedelta(hours=3))
    otra = db.crear_reserva(socio['id'], spinning['id'], AHORA, estado='cancelada')

    def ids(**filtros):
        return [x['id'] for x in cliente.get('/recepcion/reservas', params=filtros, headers=ADMIN).json()]

    assert ids() == [otra['id'], reserva['id']]
    assert ids(sentido='desc') == [reserva['id'], otra['id']]
    assert ids(estado='confirmada') == [reserva['id']]
    assert ids(clase_id=spinning['id']) == [otra['id']]


def test_exporta_reservas(cliente, reserva):
    r = cliente.get('/recepcion/exportar/reservas', params={'ids': str(reserva['id'])}, headers=ADMIN)
    assert r.text.splitlines() == ['reserva,socio,clase,fecha,estado',
                                   f"{reserva['id']},Ana Pérez,Yoga,11/11 a las 12:00,confirmada"]


def test_anota_la_llegada(cliente, yoga, reserva):
    assert cliente.post(f"/recepcion/reservas/{reserva['id']}/llegada", headers=ADMIN).status_code == 200
    [asistente] = cliente.get(f"/recepcion/clases/{yoga['id']}/asistentes", headers=ADMIN).json()
    assert asistente['nombre'] == 'Ana Pérez' and asistente['llegada'] == db.a_texto(AHORA)


def test_una_consulta_de_punta_a_punta(cliente, socio):
    r = cliente.post('/autogestion/consultas', json={'asunto': 'Plan', 'texto': '¿Puedo cambiarlo?'},
                     headers=auth(socio))
    assert r.status_code == 201
    numero = r.json()['id']
    r = cliente.post(f'/recepcion/consultas/{numero}/mensajes', json={'texto': 'Sí, pasá cuando quieras'},
                     headers=ADMIN)
    assert r.status_code == 201
    assert [c['asunto'] for c in db.correos()] == ['Respuesta a tu consulta: Plan']
    consulta = cliente.get(f'/autogestion/consultas/{numero}', headers=auth(socio)).json()
    assert [(m['autor'], m['texto']) for m in consulta['mensajes']] == [
        ('socio', '¿Puedo cambiarlo?'), ('recepcion', 'Sí, pasá cuando quieras')]
    cliente.post(f'/recepcion/consultas/{numero}/cerrar', headers=ADMIN)
    r = cliente.post(f'/autogestion/consultas/{numero}/mensajes', json={'texto': 'Gracias'}, headers=auth(socio))
    assert r.status_code == 409


def test_el_socio_cambia_su_contacto(cliente, socio):
    r = cliente.patch('/autogestion/perfil', json={'telefono': '099 000 111'}, headers=auth(socio))
    assert r.json()['telefono'] == '099 000 111'
    assert cliente.get('/autogestion/perfil', headers=auth(socio)).json()['telefono'] == '099 000 111'


def test_cada_parte_pide_sus_credenciales(cliente, socio):
    assert cliente.get('/recepcion/socios', headers=auth(socio)).status_code == 401
    assert cliente.get('/autogestion/perfil', headers=ADMIN).status_code == 401
