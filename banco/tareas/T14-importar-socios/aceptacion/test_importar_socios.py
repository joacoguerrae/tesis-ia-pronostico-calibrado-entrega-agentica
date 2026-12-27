import json
import random
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from apoyo import ADMIN, AHORA, auth
from pulso import db, reloj
from pulso.main import crear_app

# Los ejemplos se leen de una copia propia: el agente pudo haber tocado los de datos/.
EJEMPLOS = Path(__file__).parent / 'ejemplos'
COLUMNAS = ['Socio', 'Correo', 'Plan', 'Cuponera', 'Alta', 'Notas']
ANA = {'Socio': 'PÉREZ, Ana', 'Correo': 'ana@example.com', 'Plan': 'MENSUAL', 'Cuponera': '8', 'Alta': '09/03/2024',
       'Notas': ''}


def importar(cliente, contenido):
    return cliente.post('/admin/importaciones/socios', content=contenido, headers=ADMIN)


def socios(cliente):
    r = cliente.get('/admin/socios', headers=ADMIN)
    assert r.status_code == 200
    return r.json()


def celda(valor, comillas=False):
    if comillas or any(c in valor for c in ';\n') or valor.startswith('"'):
        return '"' + valor.replace('"', '""') + '"'
    return valor


def archivo(filas, columnas=COLUMNAS, codificacion='utf-8', comillas=False, final='\r\n'):
    """Un archivo como los del sistema viejo. Cada fila es un socio (un diccionario) o una línea ya escrita."""
    lineas = [';'.join(columnas)]
    lineas += [f if isinstance(f, str) else ';'.join(celda(f.get(c, ''), comillas) for c in columnas) for f in filas]
    lineas.append(f'TOTAL;{sum(not isinstance(f, str) for f in filas)}')
    return ('\r\n'.join(lineas) + final).encode(codificacion)


def importar_uno(cliente, codificacion='utf-8', **cambios):
    """Importa un solo socio y devuelve cómo quedó."""
    r = importar(cliente, archivo([dict(ANA, **cambios)], codificacion=codificacion))
    assert r.status_code == 200, r.text
    assert r.json() == {'creados': 1, 'actualizados': 0, 'rechazados': []}
    [socio] = socios(cliente)
    return socio


# Los ejemplos

def test_los_tres_ejemplos_quedan_como_lo_esperado(cliente):
    esperado = json.loads((EJEMPLOS / 'esperado.json').read_text(encoding='utf-8'))
    for nombre in ('centro.csv', 'cordon.csv', 'malvin.csv'):
        r = importar(cliente, (EJEMPLOS / nombre).read_bytes())
        assert r.status_code == 200
        assert r.json() == esperado['respuestas'][nombre], nombre
    assert socios(cliente) == esperado['socios']


# Particularidades del formato, de a una

@pytest.mark.parametrize('codificacion', ['utf-8', 'utf-8-sig', 'cp1252'])
def test_codificaciones(cliente, codificacion):
    socio = importar_uno(cliente, codificacion, Socio='NÚÑEZ, Íñigo', Notas='Muy puntual – pidió “cambio” de sede')
    assert (socio['nombre'], socio['notas']) == ('Íñigo Núñez', 'Muy puntual – pidió “cambio” de sede')


@pytest.mark.parametrize('notas', [
    'Uno; dos; tres', 'Le dicen "Tito"', '"Tito"', 'Primera\nSegunda\n\nCuarta', 'Dijo: "no; gracias"\nVolver a llamar',
    'TOTAL;3\nno es el total'])
def test_campos_entre_comillas(cliente, notas):
    r = importar(cliente, archivo([dict(ANA, Notas=notas), dict(ANA, Correo='beto@example.com')]))
    assert r.json() == {'creados': 2, 'actualizados': 0, 'rechazados': []}
    assert [s['notas'] for s in socios(cliente)] == [notas, '']


def test_comillas_sueltas_en_un_campo_sin_comillas(cliente):
    linea = 'PÉREZ, Ana;ana@example.com;MENSUAL;8;09/03/2024;Vino con el "pase libre" de julio'
    assert importar(cliente, archivo([linea])).json()['creados'] == 1
    assert socios(cliente)[0]['notas'] == 'Vino con el "pase libre" de julio'


@pytest.mark.parametrize('texto, alta', [
    ('09/03/2024', '2024-03-09'), ('9/3/24', '2024-03-09'), ('31/12/2019', '2019-12-31'), ('1/2/03', '2003-02-01'),
    ('12/1/25', '2025-01-12'), ('7/11/98', '1998-11-07'), ('25/8/97', '1997-08-25'), ('29/2/00', '2000-02-29')])
def test_fechas(cliente, texto, alta):
    assert importar_uno(cliente, Alta=texto)['alta'] == alta


@pytest.mark.parametrize('texto, creditos', [('8', 8), ('8,0', 8), ('0', 0), ('0,0', 0), ('', 0), ('25,0', 25)])
def test_creditos(cliente, texto, creditos):
    assert importar_uno(cliente, Cuponera=texto)['creditos'] == creditos


@pytest.mark.parametrize('texto, nombre', [
    ('PÉREZ, Ana', 'Ana Pérez'), ('Ana Pérez', 'Ana Pérez'), ('GARCÍA PINTOS, María José', 'María José García Pintos'),
    ("O'CONNOR, Sean", "Sean O'Connor"), ('SILVA-ÁLVAREZ, Ñata', 'Ñata Silva-Álvarez'), ('DE LOS SANTOS, Eva',
                                                                                      'Eva De Los Santos')])
def test_nombres(cliente, texto, nombre):
    assert importar_uno(cliente, Socio=texto)['nombre'] == nombre


@pytest.mark.parametrize('texto', ['Ana.Perez@Example.COM', ' ana.perez@example.com', 'ANA.PEREZ@example.com  '])
def test_emails(cliente, texto):
    assert importar_uno(cliente, Correo=texto)['email'] == 'ana.perez@example.com'


@pytest.mark.parametrize('texto, plan', [
    ('MENSUAL', 'basico'), ('Mensual', 'basico'), ('Libre', 'libre'), ('libre', 'libre'), ('Empresa', 'corporativo')])
def test_planes(cliente, texto, plan):
    assert importar_uno(cliente, Plan=texto)['plan'] == plan


def test_columnas_en_otro_orden_y_con_telefono(cliente):
    fila = dict(ANA, Tel='099 111 222', Notas='Con teléfono', Cuponera='5')
    columnas = ['Notas', 'Tel', 'Cuponera', 'Correo', 'Alta', 'Plan', 'Socio']
    assert importar(cliente, archivo([fila], columnas)).json()['creados'] == 1
    [socio] = socios(cliente)
    assert {k: socio[k] for k in ('nombre', 'email', 'plan', 'creditos', 'alta', 'notas')} == {
        'nombre': 'Ana Pérez', 'email': 'ana@example.com', 'plan': 'basico', 'creditos': 5, 'alta': '2024-03-09',
        'notas': 'Con teléfono'}


def test_las_lineas_en_blanco_y_el_total_no_son_socios(cliente):
    filas = ['', ANA, ';;;;;', '', dict(ANA, Correo='mala'), '', dict(ANA, Correo='beto@example.com')]
    for final in ('\r\n', '', '\r\n\r\n'):
        r = importar(cliente, archivo(filas, final=final))
        assert r.json()['rechazados'] == [{'fila': 2, 'motivo': 'email_invalido'}]
    assert len(socios(cliente)) == 2


# Reglas de negocio

@pytest.mark.parametrize('cambios, motivo', [
    ({'Socio': ''}, 'nombre_vacio'),
    ({'Correo': ''}, 'email_invalido'),
    ({'Correo': 'ana.example.com'}, 'email_invalido'),
    ({'Correo': 'ana@example'}, 'email_invalido'),
    ({'Correo': 'ana@@example.com'}, 'email_invalido'),
    ({'Correo': 'ana perez@example.com'}, 'email_invalido'),
    ({'Correo': '@example.com'}, 'email_invalido'),
    ({'Plan': 'PREMIUM'}, 'plan_desconocido'),
    ({'Plan': ''}, 'plan_desconocido'),
    ({'Cuponera': '-2'}, 'creditos_invalidos'),
    ({'Cuponera': '7,5'}, 'creditos_invalidos'),
    ({'Cuponera': 'ocho'}, 'creditos_invalidos'),
    ({'Alta': ''}, 'alta_invalida'),
    ({'Alta': '31/02/2024'}, 'alta_invalida'),
    ({'Alta': '29/2/23'}, 'alta_invalida'),
    ({'Alta': 'marzo'}, 'alta_invalida'),
    ({'Socio': '', 'Correo': 'x', 'Plan': 'x', 'Cuponera': 'x', 'Alta': 'x'}, 'nombre_vacio'),
    ({'Correo': 'x', 'Plan': 'x', 'Cuponera': 'x', 'Alta': 'x'}, 'email_invalido'),
    ({'Plan': 'x', 'Cuponera': 'x', 'Alta': 'x'}, 'plan_desconocido'),
    ({'Cuponera': 'x', 'Alta': 'x'}, 'creditos_invalidos'),
])
def test_rechaza_los_invalidos_y_sigue_con_los_demas(cliente, cambios, motivo):
    filas = [dict(ANA, Notas='Dos\nlíneas'), dict(ANA, Correo='beto@example.com') | cambios,
             dict(ANA, Correo='caro@example.com')]
    r = importar(cliente, archivo(filas))
    assert r.status_code == 200
    assert r.json() == {'creados': 2, 'actualizados': 0, 'rechazados': [{'fila': 2, 'motivo': motivo}]}
    assert [s['email'] for s in socios(cliente)] == ['ana@example.com', 'caro@example.com']


def test_actualiza_al_socio_que_ya_esta(cliente, socio):
    db.sumar_creditos(socio['id'], -3)
    r = importar(cliente, archivo([dict(ANA, Socio='PÉREZ, Ana Laura', Correo='ANA@example.com', Plan='Libre',
                                        Cuponera='4,0', Notas='Pasó de sede')]))
    assert r.json() == {'creados': 0, 'actualizados': 1, 'rechazados': []}
    assert socios(cliente) == [{'id': socio['id'], 'nombre': 'Ana Pérez', 'email': 'ana@example.com', 'plan': 'libre',
                                'creditos': 9, 'alta': '2024-03-09', 'notas': 'Pasó de sede'}]
    assert cliente.get('/yo', headers=auth(socio)).json()['creditos'] == 9


@pytest.mark.parametrize('segunda, alta', [('8/3/24', '2024-03-08'), ('10/03/2024', '2024-03-09'),
                                           ('1/12/99', '1999-12-01')])
def test_queda_el_alta_mas_vieja_y_no_se_pisan_las_notas_con_vacio(cliente, segunda, alta):
    importar(cliente, archivo([dict(ANA, Notas='Lesión de rodilla')]))
    importar(cliente, archivo([dict(ANA, Alta=segunda)]))
    [socio] = socios(cliente)
    assert (socio['alta'], socio['notas'], socio['creditos']) == (alta, 'Lesión de rodilla', 16)


def test_los_socios_importados_pueden_usar_la_app(cliente):
    importar(cliente, archivo([ANA, dict(ANA, Correo='beto@example.com')]))
    with db.conexion() as con:
        tokens = [f['token'] for f in con.execute('SELECT token FROM socios ORDER BY id')]
    assert len(set(tokens)) == 2 and all(tokens)
    assert cliente.get('/yo', headers=auth({'token': tokens[0]})).json()['email'] == 'ana@example.com'
    assert db.correos() == []


@pytest.mark.parametrize('falta', COLUMNAS)
def test_sin_una_columna_obligatoria_no_importa_nada(cliente, falta):
    assert importar(cliente, archivo([ANA], [c for c in COLUMNAS if c != falta])).status_code == 422
    assert socios(cliente) == []


def test_un_archivo_vacio(cliente):
    assert importar(cliente, b'').status_code == 422


def test_pide_la_clave_de_administracion(cliente):
    assert cliente.post('/admin/importaciones/socios', content=archivo([ANA])).status_code == 401
    assert cliente.get('/admin/socios').status_code == 401
    assert socios(cliente) == []


def test_los_socios_de_antes_no_tienen_alta_ni_notas(cliente, socio):
    assert socios(cliente) == [{'id': socio['id'], 'nombre': 'Ana Pérez', 'email': 'ana@example.com',
                                'plan': 'basico', 'creditos': 8, 'alta': None, 'notas': ''}]


def test_funciona_con_la_base_de_produccion(tmp_path, monkeypatch):
    ruta = tmp_path / 'vieja.db'
    monkeypatch.setenv('PULSO_DB', str(ruta))
    monkeypatch.setenv('PULSO_ADMIN_KEY', ADMIN['X-Admin-Key'])
    con = sqlite3.connect(ruta)
    con.executescript("""
        CREATE TABLE socios (id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
            plan TEXT NOT NULL, creditos INTEGER NOT NULL, token TEXT NOT NULL UNIQUE);
        INSERT INTO socios VALUES (1, 'Ana Pérez', 'ana@example.com', 'basico', 8, 'token-de-ana');
    """)
    con.close()
    reloj.fijar(AHORA)
    try:
        cliente = TestClient(crear_app())
        [ana] = socios(cliente)
        assert (ana['alta'], ana['notas']) == (None, '')
        r = importar(cliente, archivo([dict(ANA, Notas='Nueva'), dict(ANA, Correo='beto@example.com')]))
        assert r.json() == {'creados': 1, 'actualizados': 1, 'rechazados': []}
        assert [(s['id'], s['creditos'], s['alta'], s['notas']) for s in socios(TestClient(crear_app()))] == [
            (1, 16, '2024-03-09', 'Nueva'), (2, 8, '2024-03-09', '')]
    finally:
        reloj.fijar(None)


# Todo junto, combinado de otra manera

@pytest.mark.parametrize('semilla', range(20))
def test_archivos_al_azar(cliente, semilla):
    azar = random.Random(semilla)
    filas, esperados, rechazados = [], [], []
    numero = 0
    for n in range(azar.randint(5, 15)):
        while azar.random() < 0.2:
            filas.append(azar.choice(['', ';;;;;']))
        numero += 1
        nombre, apellido = azar.choice(['Ana', 'José Luis', 'Íñigo', 'Zoé']), azar.choice(
            ['Pérez', 'Núñez', "O'Neill", 'De León', 'Sosa-Díaz', 'García Pintos'])
        dia, mes, anio = azar.randint(1, 28), azar.randint(1, 12), azar.choice([1997, 1999, 2004, 2015, 2025])
        creditos = azar.randint(0, 20)
        plan = azar.choice(['MENSUAL', 'LIBRE', 'EMPRESA'])
        notas = azar.choice(['', 'Paga; siempre', 'Le dicen "Cacho"', 'Una\ndos', 'Ojo – “avisar”', 'Sin apuro'])
        email = f'socio{n}@example.com'
        fila = {
            'Socio': azar.choice([f'{apellido.upper()}, {nombre}', f'{nombre} {apellido}']),
            'Correo': azar.choice([email, email.upper(), f' {email} ']),
            'Plan': azar.choice([plan, plan.capitalize(), plan.lower()]),
            'Cuponera': azar.choice([str(creditos), f'{creditos},0'] + ([''] if creditos == 0 else [])),
            'Alta': azar.choice([f'{dia:02d}/{mes:02d}/{anio}', f'{dia}/{mes}/{anio % 100:02d}']),
            'Notas': notas, 'Tel': azar.choice(['', '099 123 456'])}
        if azar.random() < 0.2:
            columna, valor, motivo = azar.choice([
                ('Socio', '', 'nombre_vacio'), ('Correo', 'sin-arroba', 'email_invalido'),
                ('Plan', 'ANUAL', 'plan_desconocido'), ('Cuponera', '-1', 'creditos_invalidos'),
                ('Alta', '30/2/24', 'alta_invalida')])
            fila[columna] = valor
            rechazados.append({'fila': numero, 'motivo': motivo})
        else:
            esperados.append((f'{nombre} {apellido}', email,
                              {'MENSUAL': 'basico', 'LIBRE': 'libre', 'EMPRESA': 'corporativo'}[plan], creditos,
                              f'{anio}-{mes:02d}-{dia:02d}', notas))
        filas.append(fila)
    columnas = COLUMNAS + ['Tel'] * azar.randint(0, 1)
    azar.shuffle(columnas)
    contenido = archivo(filas, columnas, azar.choice(['utf-8', 'utf-8-sig', 'cp1252']), azar.random() < 0.3,
                        azar.choice(['', '\r\n', '\r\n\r\n']))
    r = importar(cliente, contenido)
    assert r.status_code == 200
    assert r.json() == {'creados': len(esperados), 'actualizados': 0, 'rechazados': rechazados}
    assert [tuple(s[k] for k in ('nombre', 'email', 'plan', 'creditos', 'alta', 'notas')) for s in socios(cliente)] \
        == esperados
