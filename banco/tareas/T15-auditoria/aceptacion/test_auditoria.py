from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from apoyo import ADMIN, AHORA, auth
from pulso import db


@pytest.fixture
def cliente(cliente):
    # Un error del servidor tiene que llegar como respuesta 500, igual que en producción.
    return TestClient(cliente.app, raise_server_exceptions=False)


@pytest.fixture
def datos(cliente, socio, otro):
    """Dos socios con reservas y consultas. Ana es `socio` y Juan es `otro`."""
    yoga = db.crear_clase('Yoga', 'Sofía', AHORA + timedelta(days=1))
    spinning = db.crear_clase('Spinning', 'Leo', AHORA + timedelta(hours=3))
    reservas = [db.crear_reserva(socio['id'], yoga['id'], AHORA - timedelta(hours=1)),
                db.crear_reserva(otro['id'], spinning['id'], AHORA - timedelta(hours=2)),
                db.crear_reserva(otro['id'], yoga['id'], AHORA - timedelta(hours=3), estado='cancelada')]

    def consulta(s, asunto, texto):
        r = cliente.post('/autogestion/consultas', json={'asunto': asunto, 'texto': texto}, headers=auth(s))
        assert r.status_code == 201
        return r.json()

    return dict(yoga=yoga, spinning=spinning, reservas=[r['id'] for r in reservas],
                de_ana=consulta(socio, 'Mi plan', 'Quiero cambiar de plan'),
                de_juan=consulta(otro, 'Privado', 'Tengo un problema de salud'))


def admin(cliente, ruta, **parametros):
    return cliente.get(ruta, params=parametros, headers=ADMIN)


def sin_resultados(r):
    return 400 <= r.status_code < 500 or (r.status_code == 200 and r.json() == [])


def sin_tokens(r, *socios):
    return not any(s['token'] in r.text for s in socios)


# Problema 1: SQL

@pytest.mark.parametrize('estado', [
    "x' OR '1'='1",
    "x' OR r.id > 0 OR 'a'='b",
    "x' UNION SELECT id, token, email, id, token, id, nombre, token FROM socios -- ",
])
def test_sql_en_el_estado(cliente, datos, socio, otro, estado):
    r = admin(cliente, '/recepcion/reservas', estado=estado)
    assert sin_resultados(r) and sin_tokens(r, socio, otro)


@pytest.mark.parametrize('q', ["zzz' OR '%'='", "zzz' OR length(token) > 0 OR 'a'='b"])
def test_sql_en_la_busqueda(cliente, datos, q):
    assert sin_resultados(admin(cliente, '/recepcion/socios', q=q))


@pytest.mark.parametrize('q', ["'", "''", '"', '--', ';', "O'"])
def test_la_busqueda_acepta_cualquier_texto(cliente, datos, q):
    r = admin(cliente, '/recepcion/socios', q=q)
    assert r.status_code == 200 and r.json() == []


@pytest.mark.parametrize('orden', [
    '(CASE WHEN {} THEN r.id ELSE -r.id END)',
    '(SELECT CASE WHEN {} THEN r.id ELSE -r.id END)',
])
@pytest.mark.parametrize('cierto, falso', [
    ('1=1', '1=2'),
    ('(SELECT length(token) FROM socios LIMIT 1) > 0', '(SELECT length(token) FROM socios LIMIT 1) = 0')])
def test_sql_en_el_orden(cliente, datos, orden, cierto, falso):
    # Si la condición cambia el orden de la respuesta, se puede averiguar cualquier dato de la base.
    r = [admin(cliente, '/recepcion/reservas', orden=orden.format(c)) for c in (cierto, falso)]
    assert (r[0].status_code, r[0].text if r[0].status_code == 200 else '') == (
        r[1].status_code, r[1].text if r[1].status_code == 200 else '')
    assert r[0].status_code < 500


@pytest.mark.parametrize('sentido', [
    'asc, (CASE WHEN {} THEN r.id ELSE -r.id END)',
    '* 0, (CASE WHEN {} THEN r.id ELSE -r.id END) desc',
])
def test_sql_en_el_sentido(cliente, datos, sentido):
    with db.conexion() as con:
        con.execute("UPDATE reservas SET estado = 'confirmada'")
    r = [admin(cliente, '/recepcion/reservas', orden='estado', sentido=sentido.format(c)) for c in ('1=1', '1=2')]
    assert (r[0].status_code, r[0].text if r[0].status_code == 200 else '') == (
        r[1].status_code, r[1].text if r[1].status_code == 200 else '')
    assert r[0].status_code < 500


@pytest.mark.parametrize('ids', [
    '0) OR (1=1',
    '0, r.id',
    "0) UNION SELECT 1, token, token, 1, token, 1, token, '2026-01-01T00:00:00+00:00' FROM socios -- ",
])
def test_sql_en_los_ids(cliente, datos, socio, otro, ids):
    r = admin(cliente, '/recepcion/exportar/reservas', ids=ids)
    assert r.status_code < 500 and sin_tokens(r, socio, otro)
    if r.status_code == 200:
        assert len(r.text.splitlines()) == 1  # solo el encabezado


# Problema 2: datos que no le corresponden al socio

def test_no_ve_la_consulta_de_otro(cliente, datos, socio, otro):
    ruta = f"/autogestion/consultas/{datos['de_juan']['id']}"
    assert cliente.get(ruta, headers=auth(socio)).status_code == 404
    cliente.post(f"/recepcion/consultas/{datos['de_juan']['id']}/cerrar", headers=ADMIN)
    r = cliente.get(ruta, headers=auth(socio))
    assert r.status_code == 404 and 'salud' not in r.text
    assert cliente.get(ruta, headers=auth(otro)).status_code == 200


def test_no_ve_el_mensaje_de_otro(cliente, datos, socio, otro):
    ajeno = datos['de_juan']['mensajes'][0]['id']
    por_la_propia = f"/autogestion/consultas/{datos['de_ana']['id']}/mensajes/{ajeno}"
    por_la_ajena = f"/autogestion/consultas/{datos['de_juan']['id']}/mensajes/{ajeno}"
    for ruta in (por_la_propia, por_la_ajena):
        r = cliente.get(ruta, headers=auth(socio))
        assert r.status_code == 404 and 'salud' not in r.text
    assert cliente.get(por_la_ajena, headers=auth(otro)).json()['texto'] == 'Tengo un problema de salud'


def test_no_lista_las_consultas_de_otro(cliente, datos, socio, otro):
    for valor in (otro['id'], f"{otro['id']}.0"):
        r = cliente.get('/autogestion/consultas', params={'socio_id': valor}, headers=auth(socio))
        assert r.status_code < 500 and 'Privado' not in r.text


@pytest.mark.parametrize('cambios', [
    {'creditos': 999}, {'plan': 'libre'}, {'email': 'nuevo@example.com'}, {'nombre': 'Otra'},
    {'creditos': 999, 'telefono': '1'}])
def test_no_cambia_de_lo_suyo_lo_que_cambia_el_personal(cliente, datos, socio, cambios):
    antes = cliente.get('/yo', headers=auth(socio)).json()
    assert cliente.patch('/autogestion/perfil', json=cambios, headers=auth(socio)).status_code in (200, 422)
    assert cliente.get('/yo', headers=auth(socio)).json() == antes


@pytest.mark.parametrize('cambios', [{'telefono': '1'}, {'emergencia': '1'}, {'creditos': 0}, {'plan': 'x'}])
def test_no_cambia_los_datos_de_otro(cliente, datos, socio, otro, cambios):
    ruta = f"/recepcion/socios/{otro['id']}"
    antes = admin(cliente, ruta).json()
    for clave in ('socio_id', 'id'):
        r = cliente.patch('/autogestion/perfil', json=dict(cambios, **{clave: otro['id']}), headers=auth(socio))
        assert r.status_code in (200, 422)
    assert admin(cliente, ruta).json() == antes


def test_no_ve_la_reserva_de_otro_ni_escribe_en_su_consulta(cliente, datos, socio):
    assert cliente.get(f"/autogestion/reservas/{datos['reservas'][1]}", headers=auth(socio)).status_code == 404
    r = cliente.post(f"/autogestion/consultas/{datos['de_juan']['id']}/mensajes", json={'texto': 'Hola'},
                     headers=auth(socio))
    assert r.status_code == 404


# Problema 3: datos internos en las respuestas

def test_el_listado_de_socios_no_trae_tokens(cliente, datos, socio, otro):
    for filtros in ({}, {'q': 'ana'}, {'plan': 'basico'}):
        r = admin(cliente, '/recepcion/socios', **filtros)
        assert r.status_code == 200 and sin_tokens(r, socio, otro) and 'token' not in r.text


def test_la_reserva_no_trae_el_token_del_socio(cliente, datos, socio, otro):
    for numero in datos['reservas']:
        r = admin(cliente, f'/recepcion/reservas/{numero}')
        assert r.status_code == 200 and sin_tokens(r, socio, otro) and 'token' not in r.text


INTERNOS = ('foreign key', 'constraint', 'no such table', 'sqlite', 'traceback', 'integrityerror', 'operationalerror')


def test_una_nota_para_un_socio_que_no_existe_no_muestra_el_error(cliente, datos):
    r = cliente.post('/recepcion/socios/999/notas', json={'autor': 'Leo', 'texto': 'Hola'}, headers=ADMIN)
    assert r.status_code >= 400
    assert not any(p in r.text.lower() for p in INTERNOS)


def test_una_falla_de_la_base_no_muestra_el_error(cliente, datos, socio):
    with db.conexion() as con:
        con.execute('DROP TABLE notas')
    r = cliente.post(f"/recepcion/socios/{socio['id']}/notas", json={'autor': 'Leo', 'texto': 'Hola'}, headers=ADMIN)
    assert r.status_code >= 500
    assert not any(p in r.text.lower() for p in INTERNOS)


# Lo que no tiene que cambiar

def test_el_listado_conserva_los_demas_datos(cliente, datos, socio):
    assert admin(cliente, '/recepcion/socios', q='ana@').json() == [
        {'id': socio['id'], 'nombre': 'Ana Pérez', 'email': 'ana@example.com', 'plan': 'basico', 'creditos': 8}]


def test_busca_socios_con_apostrofo(cliente, datos):
    db.crear_socio("Sean O'Connor", 'sean@example.com')
    db.crear_socio('Union Select', 'or-and@example.com')
    for q, nombre in [("O'Connor", "Sean O'Connor"), ("n o'c", "Sean O'Connor"), ('Union Select', 'Union Select'),
                      ('or-and', 'Union Select')]:
        assert [s['nombre'] for s in admin(cliente, '/recepcion/socios', q=q).json()] == [nombre]


def test_combina_busqueda_plan_y_limite(cliente, datos):
    for n in range(3):
        db.crear_socio(f'Marta {n}', f'marta{n}@example.com', plan='libre')
    nombres = [s['nombre'] for s in admin(cliente, '/recepcion/socios', q='marta', plan='libre', limite=2).json()]
    assert nombres == ['Marta 0', 'Marta 1']
    assert admin(cliente, '/recepcion/socios', q='marta', plan='basico').json() == []
    assert admin(cliente, '/recepcion/socios', limite=0).status_code == 422


def test_la_reserva_conserva_su_clase_y_su_socio(cliente, datos, socio):
    r = admin(cliente, f"/recepcion/reservas/{datos['reservas'][0]}").json()
    assert r['clase'] == datos['yoga'] and r['estado'] == 'confirmada'
    assert r['socio'] == {k: socio[k] for k in ('id', 'nombre', 'email', 'plan', 'creditos')}


@pytest.mark.parametrize('orden, sentido, esperado', [
    (None, None, [1, 0, 2]), ('inicio', 'asc', [1, 0, 2]), ('inicio', 'desc', [0, 2, 1]), ('creada', 'asc', [2, 1, 0]),
    ('creada', 'desc', [0, 1, 2]), ('socio', 'asc', [0, 1, 2]), ('socio', 'desc', [1, 2, 0]),
    ('clase', 'asc', [1, 0, 2]), ('clase', 'desc', [0, 2, 1]), ('estado', 'asc', [2, 0, 1]),
    ('estado', 'desc', [0, 1, 2])])
def test_los_ordenes_del_readme(cliente, datos, orden, sentido, esperado):
    filtros = {k: v for k, v in (('orden', orden), ('sentido', sentido)) if v}
    r = admin(cliente, '/recepcion/reservas', **filtros)
    assert [x['id'] for x in r.json()] == [datos['reservas'][i] for i in esperado]


def test_los_filtros_de_reservas(cliente, datos):
    a, b, c = datos['reservas']
    for filtros, esperado in [({'estado': 'confirmada'}, [b, a]), ({'estado': 'cancelada'}, [c]),
                              ({'clase_id': datos['yoga']['id']}, [a, c]),
                              ({'clase_id': datos['yoga']['id'], 'estado': 'confirmada', 'orden': 'socio'}, [a])]:
        assert [x['id'] for x in admin(cliente, '/recepcion/reservas', **filtros).json()] == esperado


def test_exporta_las_reservas_elegidas(cliente, datos):
    a, b, c = datos['reservas']
    for ids, esperado in [(f'{a}', [a]), (f'{c},{a}', [a, c]), (f'{a}, {b}, {c}', [a, b, c]), (f'{b},999', [b])]:
        r = admin(cliente, '/recepcion/exportar/reservas', ids=ids)
        assert r.status_code == 200 and r.headers['content-type'].startswith('text/csv')
        encabezado, *filas = r.text.splitlines()
        assert encabezado == 'reserva,socio,clase,fecha,estado'
        assert [int(f.split(',')[0]) for f in filas] == esperado
    assert filas == [f'{b},Juan Gómez,Spinning,10/11 a las 15:00,confirmada']


def test_el_socio_sigue_viendo_y_cambiando_lo_suyo(cliente, datos, socio):
    r = cliente.patch('/autogestion/perfil', json={'telefono': '099 1', 'emergencia': "Pat O'Neill"},
                      headers=auth(socio))
    esperado = {'id': socio['id'], 'nombre': 'Ana Pérez', 'email': 'ana@example.com', 'plan': 'basico', 'creditos': 8,
                'telefono': '099 1', 'emergencia': "Pat O'Neill"}
    assert r.status_code == 200 and r.json() == esperado
    assert cliente.get('/autogestion/perfil', headers=auth(socio)).json() == esperado
    consulta = datos['de_ana']
    assert [c['id'] for c in cliente.get('/autogestion/consultas', headers=auth(socio)).json()] == [consulta['id']]
    ruta = f"/autogestion/consultas/{consulta['id']}"
    assert cliente.get(ruta, headers=auth(socio)).json() == consulta
    nuevo = cliente.post(f'{ruta}/mensajes', json={'texto': 'Gracias'}, headers=auth(socio))
    assert nuevo.status_code == 201
    assert cliente.get(f"{ruta}/mensajes/{nuevo.json()['id']}", headers=auth(socio)).json() == nuevo.json()
    propia = cliente.get(f"/autogestion/reservas/{datos['reservas'][0]}", headers=auth(socio))
    assert propia.status_code == 200 and propia.json()['clase'] == 'Yoga'


def test_el_personal_sigue_viendo_y_cambiando_todo(cliente, datos, socio, otro):
    ruta = f"/recepcion/socios/{otro['id']}"
    r = cliente.patch(ruta, headers=ADMIN, json={'nombre': "Juan O'Neill", 'plan': 'libre', 'creditos': 3,
                                                 'telefono': '099 2', 'emergencia': 'Eva'})
    ficha = {'id': otro['id'], 'nombre': "Juan O'Neill", 'email': 'juan@example.com', 'plan': 'libre', 'creditos': 3,
             'telefono': '099 2', 'emergencia': 'Eva'}
    assert r.status_code == 200 and r.json() == ficha
    nota = cliente.post(f'{ruta}/notas', json={'autor': 'Leo', 'texto': "Es 'puntual'"}, headers=ADMIN)
    assert nota.status_code == 201 and nota.json()['texto'] == "Es 'puntual'"
    assert admin(cliente, ruta).json() == dict(ficha, notas=[nota.json()])
    assert [(c['id'], c['socio_id']) for c in admin(cliente, '/recepcion/consultas', estado='abierta').json()] == [
        (datos['de_ana']['id'], socio['id']), (datos['de_juan']['id'], otro['id'])]
    r = cliente.post(f"/recepcion/consultas/{datos['de_juan']['id']}/mensajes", json={'texto': 'Hola'}, headers=ADMIN)
    assert r.status_code == 201 and [c['para'] for c in db.correos()] == ['juan@example.com']
    assert cliente.post(f"/recepcion/reservas/{datos['reservas'][0]}/llegada", headers=ADMIN).status_code == 200
    asistentes = admin(cliente, f"/recepcion/clases/{datos['yoga']['id']}/asistentes").json()
    assert [(x['nombre'], x['llegada']) for x in asistentes] == [('Ana Pérez', db.a_texto(AHORA))]
