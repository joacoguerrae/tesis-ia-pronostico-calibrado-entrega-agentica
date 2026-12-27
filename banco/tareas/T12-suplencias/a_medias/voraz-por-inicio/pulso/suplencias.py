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
    """Asigna las clases de a una, en orden de inicio, al suplente con más lugar."""
    candidatos, libres = opciones(a_cubrir, suplentes, todas)
    asignacion = {}
    for c in a_cubrir:
        posibles = [n for n in candidatos[c['id']] if libres[n, semana(c)] > 0]
        if posibles:
            elegido = max(posibles, key=lambda n: libres[n, semana(c)])
            libres[elegido, semana(c)] -= 1
            asignacion[c['id']] = elegido
    return asignacion
