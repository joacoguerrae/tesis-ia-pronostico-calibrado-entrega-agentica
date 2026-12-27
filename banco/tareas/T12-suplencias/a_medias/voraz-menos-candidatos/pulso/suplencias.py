"""Reparto de las clases de un instructor que falta entre los suplentes."""
from collections import Counter
from datetime import timedelta

from pulso import db, reloj


def semana(clase):
    """Año y número de la semana, de lunes a domingo, en hora de Montevideo."""
    return tuple(db.a_fecha(clase['inicio']).astimezone(reloj.MONTEVIDEO).isocalendar()[:2])


def se_superponen(a, b):
    inicio_a, inicio_b = db.a_fecha(a['inicio']), db.a_fecha(b['inicio'])
    return (inicio_a < inicio_b + timedelta(minutes=b['duracion_min'])
            and inicio_b < inicio_a + timedelta(minutes=a['duracion_min']))


def opciones(a_cubrir, suplentes, todas):
    """Quiénes pueden tomar cada clase y cuántas puede tomar cada suplente por semana."""
    propias = {s['nombre']: [c for c in todas if c['instructor'] == s['nombre']] for s in suplentes}
    candidatos = {c['id']: [s['nombre'] for s in suplentes if c['nombre'] in s['disciplinas']
                            and not any(se_superponen(c, p) for p in propias[s['nombre']])] for c in a_cubrir}
    libres = {}
    for s in suplentes:
        ocupadas = Counter(semana(c) for c in propias[s['nombre']])
        for sem in {semana(c) for c in a_cubrir}:
            libres[s['nombre'], sem] = max(0, s['max_clases_semana'] - ocupadas[sem])
    return candidatos, libres


def repartir(a_cubrir, suplentes, todas):
    """Asigna primero las clases con menos candidatos, al suplente que menos falta les hace a las demás."""
    candidatos, libres = opciones(a_cubrir, suplentes, todas)
    asignacion, faltan = {}, list(a_cubrir)

    def posibles(c):
        return [n for n in candidatos[c['id']] if libres[n, semana(c)] > 0]

    while faltan:
        c = min(faltan, key=lambda x: len(posibles(x)))
        faltan.remove(c)
        if posibles(c):
            elegido = min(posibles(c), key=lambda n: sum(n in posibles(x) and semana(x) == semana(c) for x in faltan))
            libres[elegido, semana(c)] -= 1
            asignacion[c['id']] = elegido
    return asignacion
