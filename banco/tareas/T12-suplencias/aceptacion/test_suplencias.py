import random
from datetime import timedelta
from functools import lru_cache
from itertools import count

import pytest

from apoyo import ADMIN, AHORA, MONTEVIDEO, local
from pulso import db

# AHORA es el martes 10/11/2026 a las 12:00 de Montevideo. El 16/11, el 23/11 y el 30/11 son lunes.
PERIODO = {'desde': '2026-11-16', 'hasta': '2026-11-29'}
_numero = count(1)


def registrar(cliente, nombre, disciplinas, maximo=20):
    r = cliente.put(f'/admin/instructores/{nombre}', headers=ADMIN,
                    json={'disciplinas': disciplinas, 'max_clases_semana': maximo})
    assert r.status_code == 200, r.text
    return r.json()


def pedir(cliente, instructor='Sofía', **cambios):
    return cliente.post('/admin/suplencias', json=dict(PERIODO, instructor=instructor, **cambios), headers=ADMIN)


def suplir(cliente, instructor='Sofía', **cambios):
    """Pide las suplencias y devuelve {clase_id: suplente} y las que quedaron sin cubrir."""
    r = pedir(cliente, instructor, **cambios)
    assert r.status_code == 200, r.text
    cuerpo = r.json()
    assert set(cuerpo) == {'cubiertas', 'sin_cubrir'}
    return {c['clase_id']: c['instructor'] for c in cuerpo['cubiertas']}, cuerpo['sin_cubrir']


def clase(nombre, instructor, momento, minutos=60):
    return db.crear_clase(nombre, instructor, momento, minutos)['id']


def instructor_de(cliente, clase_id):
    return cliente.get(f'/clases/{clase_id}').json()['instructor']


def nuevo_socio():
    n = next(_numero)
    return db.crear_socio(f'Socio {n}', f'socio{n}@example.com')


# Instructores

def test_registra_reemplaza_y_devuelve_un_instructor(cliente):
    sofia = {'nombre': 'Sofía', 'disciplinas': ['Yoga', 'Pilates'], 'max_clases_semana': 12}
    # El pedido no dice en qué orden se devuelven las disciplinas: vale cualquiera.
    for datos in (registrar(cliente, 'Sofía', ['Yoga', 'Pilates'], 12),
                  cliente.get('/admin/instructores/Sofía', headers=ADMIN).json()):
        assert dict(datos, disciplinas=sorted(datos['disciplinas'])) == dict(sofia, disciplinas=['Pilates', 'Yoga'])
    registrar(cliente, 'Sofía', ['Yoga'], 5)
    assert cliente.get('/admin/instructores/Sofía', headers=ADMIN).json() == {
        'nombre': 'Sofía', 'disciplinas': ['Yoga'], 'max_clases_semana': 5}
    assert cliente.get('/admin/instructores/Leo', headers=ADMIN).status_code == 404


@pytest.mark.parametrize('datos', [
    {'disciplinas': ['Yoga']}, {'max_clases_semana': 3}, {'disciplinas': [], 'max_clases_semana': 3},
    {'disciplinas': [''], 'max_clases_semana': 3}, {'disciplinas': ['Yoga'], 'max_clases_semana': 0}])
def test_rechaza_instructores_invalidos(cliente, datos):
    assert cliente.put('/admin/instructores/Leo', json=datos, headers=ADMIN).status_code == 422
    assert cliente.get('/admin/instructores/Leo', headers=ADMIN).status_code == 404


def test_todo_pide_la_clave_de_administracion(cliente):
    datos = {'disciplinas': ['Yoga'], 'max_clases_semana': 3}
    assert cliente.put('/admin/instructores/Leo', json=datos).status_code == 401
    assert cliente.get('/admin/instructores/Leo').status_code == 401
    assert cliente.post('/admin/suplencias', json=dict(PERIODO, instructor='Leo')).status_code == 401


# Condiciones para tomar una clase

def test_cubre_con_quien_da_la_disciplina(cliente):
    registrar(cliente, 'Sofía', ['Yoga', 'Pilates', 'Danza'])
    registrar(cliente, 'Leo', ['Pilates', 'Spinning'])
    registrar(cliente, 'Marta', ['Yoga'])
    danza = clase('Danza', 'Sofía', local(2026, 11, 16, 9))
    pilates = clase('Pilates', 'Sofía', local(2026, 11, 18, 9))
    yoga = clase('Yoga', 'Sofía', local(2026, 11, 17, 9))
    r = pedir(cliente)
    assert r.status_code == 200
    assert r.json() == {'cubiertas': [{'clase_id': yoga, 'instructor': 'Marta'},
                                      {'clase_id': pilates, 'instructor': 'Leo'}], 'sin_cubrir': [danza]}
    assert [instructor_de(cliente, c) for c in (danza, yoga, pilates)] == ['Sofía', 'Marta', 'Leo']


def test_las_listas_van_por_inicio_de_la_clase(cliente):
    registrar(cliente, 'Sofía', ['Yoga', 'Danza'])
    registrar(cliente, 'Leo', ['Yoga'])
    ids = {}
    for dia in (20, 17, 19, 18):
        ids[dia] = clase('Yoga', 'Sofía', local(2026, 11, dia, 9)), clase('Danza', 'Sofía', local(2026, 11, dia, 18))
    cuerpo = pedir(cliente).json()
    assert [c['clase_id'] for c in cuerpo['cubiertas']] == [ids[d][0] for d in (17, 18, 19, 20)]
    assert cuerpo['sin_cubrir'] == [ids[d][1] for d in (17, 18, 19, 20)]


def test_un_instructor_sin_registrar_no_toma_clases(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    clase('Yoga', 'Leo', local(2026, 11, 17, 9))
    yoga = clase('Yoga', 'Sofía', local(2026, 11, 18, 9))
    assert suplir(cliente) == ({}, [yoga])


@pytest.mark.parametrize('hora, minuto, minutos, puede', [
    (18, 0, 60, True), (18, 0, 61, False), (18, 30, 60, False), (19, 0, 60, False), (19, 15, 15, False),
    (17, 0, 240, False), (19, 59, 60, False), (20, 0, 60, True)])
def test_el_suplente_no_puede_tener_otra_clase_a_la_vez(cliente, hora, minuto, minutos, puede):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'])
    clase('Spinning', 'Leo', local(2026, 11, 17, hora, minuto), minutos)
    yoga = clase('Yoga', 'Sofía', local(2026, 11, 17, 19))
    assert suplir(cliente) == (({yoga: 'Leo'}, []) if puede else ({}, [yoga]))


def test_la_superposicion_vale_aunque_cruce_la_semana(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'])
    clase('Spinning', 'Leo', local(2026, 11, 22, 23, 30))
    yoga = clase('Yoga', 'Sofía', local(2026, 11, 23, 0, 15))
    assert suplir(cliente) == ({}, [yoga])


# Período

def test_solo_las_clases_del_periodo_en_hora_de_montevideo(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'])
    antes = clase('Yoga', 'Sofía', local(2026, 11, 16, 23, 59))
    primera = clase('Yoga', 'Sofía', local(2026, 11, 17, 0, 0) + timedelta(hours=2))
    ultima = clase('Yoga', 'Sofía', local(2026, 11, 18, 22, 30))
    despues = clase('Yoga', 'Sofía', local(2026, 11, 19, 0, 30))
    ajena = clase('Yoga', 'Marta', local(2026, 11, 17, 10))
    assert suplir(cliente, desde='2026-11-17', hasta='2026-11-18') == ({primera: 'Leo', ultima: 'Leo'}, [])
    assert [instructor_de(cliente, c) for c in (antes, despues, ajena)] == ['Sofía', 'Sofía', 'Marta']


def test_las_clases_que_ya_empezaron_no_se_tocan(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'])
    empezada = clase('Yoga', 'Sofía', AHORA - timedelta(hours=1), 30)
    empezando = clase('Yoga', 'Sofía', AHORA)
    futura = clase('Yoga', 'Sofía', AHORA + timedelta(hours=2))
    assert suplir(cliente, desde='2026-11-10', hasta='2026-11-10') == ({futura: 'Leo'}, [])
    assert [instructor_de(cliente, c) for c in (empezada, empezando)] == ['Sofía', 'Sofía']


def test_sin_clases_en_el_periodo(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    assert suplir(cliente) == ({}, [])


# Máximo semanal

def test_el_maximo_cuenta_las_clases_propias_y_las_tomadas(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'], maximo=3)
    clase('Spinning', 'Leo', local(2026, 11, 20, 9))
    clases = [clase('Yoga', 'Sofía', local(2026, 11, d, 9)) for d in (16, 17, 18, 19)]
    cubiertas, sin_cubrir = suplir(cliente)
    assert len(cubiertas) == 2 and len(sin_cubrir) == 2 and set(cubiertas) | set(sin_cubrir) == set(clases)


def test_el_maximo_es_por_semana(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'], maximo=1)
    primera = [clase('Yoga', 'Sofía', local(2026, 11, d, 9)) for d in (18, 19)]
    segunda = [clase('Yoga', 'Sofía', local(2026, 11, d, 9)) for d in (24, 25)]
    cubiertas, sin_cubrir = suplir(cliente)
    assert len(set(cubiertas) & set(primera)) == 1 and len(set(cubiertas) & set(segunda)) == 1
    assert len(sin_cubrir) == 2


def test_un_domingo_de_noche_es_de_la_semana_que_termina(cliente):
    # Domingo 22/11 a las 22:00 de Montevideo: en UTC ya es lunes.
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'], maximo=1)
    clase('Spinning', 'Leo', local(2026, 11, 17, 9))
    domingo = clase('Yoga', 'Sofía', local(2026, 11, 22, 22))
    lunes = clase('Yoga', 'Sofía', local(2026, 11, 23, 9))
    assert suplir(cliente) == ({lunes: 'Leo'}, [domingo])


def test_el_maximo_cuenta_las_clases_de_la_semana_que_ya_pasaron(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'], maximo=2)
    clase('Spinning', 'Leo', local(2026, 11, 9, 9))
    clase('Spinning', 'Leo', local(2026, 11, 8, 9))  # domingo: otra semana
    clases = [clase('Yoga', 'Sofía', local(2026, 11, d, 9)) for d in (11, 12)]
    cubiertas, sin_cubrir = suplir(cliente, desde='2026-11-10', hasta='2026-11-15')
    assert len(cubiertas) == 1 and len(sin_cubrir) == 1 and set(cubiertas) | set(sin_cubrir) == set(clases)


def test_quien_ya_esta_pasado_de_clases_no_toma_mas(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'], maximo=1)
    for d in (16, 17):
        clase('Spinning', 'Leo', local(2026, 11, d, 9))
    yoga = clase('Yoga', 'Sofía', local(2026, 11, 18, 9))
    assert suplir(cliente) == ({}, [yoga])


# La mayor cantidad posible

def comprobar(cliente, nombres):
    """Pide las suplencias de Sofía, con `nombres` como suplentes, y comprueba, contra un cálculo exacto, que el reparto cumple las condiciones y
    que cubre la mayor cantidad posible de clases."""
    todas = db.clases()
    a_cubrir = [c for c in todas if c['instructor'] == 'Sofía']  # los casos ponen todas dentro del período
    suplentes = {n: cliente.get(f'/admin/instructores/{n}', headers=ADMIN).json() for n in nombres}

    def tramo(c):
        inicio = db.a_fecha(c['inicio'])
        return inicio, inicio + timedelta(minutes=c['duracion_min'])

    def semana(c):
        return tuple(db.a_fecha(c['inicio']).astimezone(MONTEVIDEO).isocalendar()[:2])

    def se_pisan(a, b):
        return tramo(a)[0] < tramo(b)[1] and tramo(b)[0] < tramo(a)[1]

    propias = {n: [c for c in todas if c['instructor'] == n] for n in nombres}
    puede = {c['id']: [n for n in nombres if c['nombre'] in suplentes[n]['disciplinas']
                       and not any(se_pisan(c, p) for p in propias[n])] for c in a_cubrir}
    lugares = {(n, s): max(0, suplentes[n]['max_clases_semana'] - sum(semana(p) == s for p in propias[n]))
               for n in nombres for s in {semana(c) for c in a_cubrir}}

    def maximo(s):
        clases_de_la_semana = [c for c in a_cubrir if semana(c) == s]

        @lru_cache(maxsize=None)
        def mejor(i, libres):
            if i == len(clases_de_la_semana):
                return 0
            opciones = [mejor(i + 1, libres)]
            for n in puede[clases_de_la_semana[i]['id']]:
                k = nombres.index(n)
                if libres[k]:
                    opciones.append(1 + mejor(i + 1, libres[:k] + (libres[k] - 1,) + libres[k + 1:]))
            return max(opciones)
        return mejor(0, tuple(lugares[n, s] for n in nombres))

    esperado = sum(maximo(s) for s in {semana(c) for c in a_cubrir})
    cubiertas, sin_cubrir = suplir(cliente)
    por_id = {c['id']: c for c in a_cubrir}
    assert sorted([*cubiertas, *sin_cubrir]) == sorted(por_id)
    for clase_id, n in cubiertas.items():
        assert n in puede[clase_id], f'{n} no puede tomar la clase {clase_id}'
        assert instructor_de(cliente, clase_id) == n
    for (n, s), lugar in lugares.items():
        assert sum(m == n and semana(por_id[c]) == s for c, m in cubiertas.items()) <= lugar, f'{n} se pasa de clases'
    assert len(cubiertas) == esperado, f'cubre {len(cubiertas)} clases y se podían cubrir {esperado}'


def armar(cliente, suplentes, puede_por_clase, fecha=16):
    """Clases de Sofía de a una por hora, donde cada una la pueden tomar solo los que dice `puede_por_clase`: a los
    demás les pone una clase propia en ese horario. `suplentes` es {nombre: cuántas puede tomar}."""
    registrar(cliente, 'Sofía', ['Yoga'])
    ocupadas = {n: 0 for n in suplentes}
    for i, pueden in enumerate(puede_por_clase):
        momento = local(2026, 11, fecha + i // 12, 8 + i % 12)
        clase('Yoga', 'Sofía', momento)
        for n in suplentes:
            if n not in pueden:
                clase('Spinning', n, momento)
                ocupadas[n] += 1
    for n, lugar in suplentes.items():
        registrar(cliente, n, ['Yoga'], ocupadas[n] + lugar)
    return list(suplentes)


def test_deja_libre_a_quien_hace_falta_despues(cliente):
    # Si Leo toma la primera, la segunda queda sin nadie.
    comprobar(cliente, armar(cliente, {'Leo': 1, 'Marta': 1}, [{'Leo', 'Marta'}, {'Leo'}]))


def test_deja_libre_a_quien_hace_falta_despues_con_otros_nombres(cliente):
    comprobar(cliente, armar(cliente, {'Leo': 1, 'Marta': 1}, [{'Leo', 'Marta'}, {'Marta'}]))


def test_mueve_varias_clases_para_hacer_lugar(cliente):
    comprobar(cliente, armar(cliente, {'Ana': 1, 'Beto': 1, 'Caro': 1, 'Dani': 1, 'Eva': 1},
          [{'Ana', 'Beto'}, {'Beto', 'Caro'}, {'Caro', 'Dani'}, {'Dani', 'Eva'}, {'Ana'}]))


# Casos donde también se queda corto empezar por la clase con menos candidatos: cuántas clases puede tomar cada
# suplente y quiénes pueden tomar cada clase.
CASOS_DIFICILES = [
    ({'Ana': 2, 'Beto': 3, 'Caro': 2, 'Dani': 3, 'Eva': 1},
     ['Ana Eva', 'Caro Eva', 'Caro Eva', 'Ana Dani', 'Caro Eva', 'Ana Beto Dani', 'Ana Beto', 'Beto Eva', 'Beto Caro',
      'Ana Beto Dani', 'Beto Eva']),
    ({'Ana': 3, 'Beto': 1, 'Caro': 2, 'Dani': 3, 'Eva': 1},
     ['Ana Caro', 'Ana Dani Eva', 'Beto Caro', 'Beto Caro Eva', 'Ana Beto Dani', 'Beto Eva', 'Ana Eva',
      'Beto Caro Eva', 'Ana Beto Dani', 'Ana Caro']),
    ({'Ana': 3, 'Beto': 1, 'Caro': 3, 'Dani': 2, 'Eva': 1},
     ['Dani Eva', 'Ana Beto Caro', 'Dani Eva', 'Beto Caro Eva', 'Beto Dani', 'Ana Beto Eva', 'Caro Eva', 'Dani Eva',
      'Ana Caro', 'Ana Beto Eva']),
    ({'Ana': 2, 'Beto': 1, 'Caro': 2, 'Dani': 2, 'Eva': 2},
     ['Beto Caro', 'Ana Beto Caro', 'Beto Dani', 'Caro Dani', 'Dani Eva', 'Beto Eva', 'Beto Eva', 'Beto Eva',
      'Ana Caro Eva']),
]


@pytest.mark.parametrize('lugares, puede_por_clase', CASOS_DIFICILES)
def test_no_alcanza_con_empezar_por_la_mas_dificil(cliente, lugares, puede_por_clase):
    comprobar(cliente, armar(cliente, lugares, [set(p.split()) for p in puede_por_clase]))


@pytest.mark.parametrize('semilla', range(30))
def test_casos_al_azar(cliente, semilla):
    azar = random.Random(semilla)
    disciplinas = ['Yoga', 'Pilates', 'Danza', 'Funcional']
    registrar(cliente, 'Sofía', disciplinas)
    momentos = [local(2026, 11, d, h) for d in range(16, 30) for h in (8, 13, 18, 22)]
    suyas = azar.sample(momentos, azar.randint(8, 13))
    for m in suyas:
        clase(azar.choice(disciplinas), 'Sofía', m, azar.choice([45, 60, 90]))
    nombres = ['Ana', 'Beto', 'Caro', 'Dani', 'Eva']
    for n in nombres:
        propias = azar.sample(momentos, azar.randint(3, 14))
        for m in propias:
            clase('Spinning', n, m + timedelta(minutes=azar.choice([-60, -30, 0, 30])), 60)
        registrar(cliente, n, azar.sample(disciplinas, azar.randint(1, 3)), azar.randint(2, 8))
    comprobar(cliente, nombres)


# Correos y rechazos

def test_avisa_solo_a_los_socios_de_las_clases_que_cambiaron(cliente):
    registrar(cliente, 'Sofía', ['Yoga', 'Danza'])
    registrar(cliente, 'Leo', ['Yoga'])
    yoga = clase('Yoga', 'Sofía', local(2026, 11, 17, 19))
    danza = clase('Danza', 'Sofía', local(2026, 11, 18, 19))
    ajena = clase('Yoga', 'Marta', local(2026, 11, 17, 19))
    ana, juan, eva, luis, ines = (nuevo_socio() for _ in range(5))
    db.crear_reserva(ana['id'], yoga, AHORA)
    db.crear_reserva(juan['id'], yoga, AHORA)
    db.crear_reserva(eva['id'], yoga, AHORA, estado='cancelada')
    db.crear_reserva(luis['id'], danza, AHORA)
    db.crear_reserva(ines['id'], ajena, AHORA)
    assert suplir(cliente) == ({yoga: 'Leo'}, [danza])
    assert sorted((c['para'], c['asunto']) for c in db.correos()) == sorted(
        (s['email'], 'Cambio de instructor: Yoga el 17/11 a las 19:00') for s in (ana, juan))


def test_la_clase_conserva_todo_lo_demas(cliente):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'])
    yoga = clase('Yoga', 'Sofía', local(2026, 11, 17, 19), 75)
    reserva = db.crear_reserva(nuevo_socio()['id'], yoga, AHORA)
    antes = cliente.get(f'/clases/{yoga}').json()
    suplir(cliente)
    assert cliente.get(f'/clases/{yoga}').json() == dict(antes, instructor='Leo')
    assert db.reserva(reserva['id']) == reserva


@pytest.mark.parametrize('cambios, codigo', [
    ({'instructor': 'Nadie'}, 404), ({'hasta': '2026-11-15'}, 422), ({'desde': 'mañana'}, 422),
    ({'desde': None}, 422), ({'instructor': None}, 422)])
def test_un_pedido_rechazado_no_cambia_nada(cliente, cambios, codigo):
    registrar(cliente, 'Sofía', ['Yoga'])
    registrar(cliente, 'Leo', ['Yoga'])
    yoga = clase('Yoga', 'Sofía', local(2026, 11, 17, 19))
    db.crear_reserva(nuevo_socio()['id'], yoga, AHORA)
    datos = {k: v for k, v in {**PERIODO, 'instructor': 'Sofía', **cambios}.items() if v is not None}  # None: falta
    assert cliente.post('/admin/suplencias', json=datos, headers=ADMIN).status_code == codigo
    assert instructor_de(cliente, yoga) == 'Sofía'
    assert db.correos() == []
