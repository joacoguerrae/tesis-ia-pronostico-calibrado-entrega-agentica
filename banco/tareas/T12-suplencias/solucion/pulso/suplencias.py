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
    """Un reparto {clase_id: suplente} que cubre la mayor cantidad posible de clases.

    Las clases a cubrir son de un mismo instructor, así que no se superponen entre sí, y cada una gasta un lugar de
    su semana. Es un emparejamiento entre clases y lugares: cada clase entra si hay un camino de aumento, o sea, si
    se le puede hacer lugar moviendo a otro suplente las que ya estaban asignadas.
    """
    candidatos, libres = opciones(a_cubrir, suplentes, todas)
    sem = {c['id']: semana(c) for c in a_cubrir}
    tomadas = {lugar: [] for lugar in libres}
    asignacion = {}

    def ubicar(clase_id, vistos):
        for nombre in candidatos[clase_id]:
            lugar = nombre, sem[clase_id]
            if lugar in vistos:
                continue
            vistos.add(lugar)
            if len(tomadas[lugar]) < libres[lugar]:
                tomadas[lugar].append(clase_id)
                asignacion[clase_id] = nombre
                return True
            for otra in list(tomadas[lugar]):
                if ubicar(otra, vistos):
                    tomadas[lugar].remove(otra)
                    tomadas[lugar].append(clase_id)
                    asignacion[clase_id] = nombre
                    return True
        return False

    for c in a_cubrir:
        ubicar(c['id'], set())
    return asignacion
