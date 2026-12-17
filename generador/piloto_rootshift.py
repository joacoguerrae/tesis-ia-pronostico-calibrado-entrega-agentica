"""Del piloto de Rootshift a la decisión de alcance.

Lo mismo que piloto.py, pero sobre corridas de Rootshift (una story entregada de punta a punta por
corrida): controles de la corrida, ruido entre repeticiones de la misma story, comparado con el del
banco y el de DeepSWE que ya calculó piloto.py, y el menor efecto que detectaría el generador según la
cantidad de stories y de repeticiones por versión, con lo que cuesta cada comparación.

Uso: python piloto_rootshift.py CARPETA [EVAL=STORY ...]
Los pares EVAL=STORY solo hacen falta si algún outcome quedó con un target que no es una story.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import rootshift
from formato import METRICAS
from piloto import ruido
from potencia import menor_efecto_por_diseno, sorteos

SALIDA = Path(__file__).parent / 'resultados'
STORIES = [4, 6, 8, 10, 15]
REPETICIONES = [3, 5]

rng = np.random.default_rng(2026)


def ruido_de_referencia():
    """Desvío del banco y de DeepSWE, tal como quedó en el resumen del piloto del banco."""
    texto = (SALIDA / 'piloto_piloto-8-tareas.txt').read_text()
    filas = {}
    for m in METRICAS:
        x = re.search(rf'^{m}\s+([\d.]+)\s+[\d.]+ a [\d.]+\s+\d+\s+([\d.]+)', texto, re.M)
        filas[m] = dict(banco=float(x[1]), deepswe=float(x[2]))
    return pd.DataFrame(filas).T


def controles(c):
    return pd.Series({
        'corridas': len(c),
        'stories': c.tarea.nunique(),
        'versiones': c.version.nunique(),
        'outcome distinto de done': (c.outcome != 'done').sum(),
        'última eval sin pasar todos los escenarios': (c.escenarios_pasados != c.escenarios).sum(),
        'story tomada de la eval (target mal anotado)': c.tarea_por_eval.sum(),
        'sin costo (falta el stream de Claude Code)': c.costo_usd.isna().sum(),
        'algún subagente o la sesión en otro modelo': (~c.modelo_ok).sum(),
    })


def main(carpeta, eval_a_story):
    c = rootshift.cargar(carpeta, eval_a_story)
    desvios = ruido(c)
    desvios = desvios.join(ruido_de_referencia())
    pares = pd.read_csv(SALIDA / 'pares_esfuerzo.csv')
    tau = pd.Series({m: pares[f'tau_{m}'].median() for m in METRICAS})
    azar = {n: sorteos(n, rng) for n in STORIES}
    plan = menor_efecto_por_diseno(desvios.desvio, tau, STORIES, REPETICIONES, azar)
    plan.insert(4, 'presupuesto_usd', (plan.corridas * c.costo_usd.mean()).round())
    for m in desvios.index[desvios.desvio == 0]:
        plan.loc[plan.escenario == 'efecto parejo', m] = 'sin variación'
    plan = plan.rename(columns={'tareas': 'stories'})

    pd.set_option('display.width', 220)
    por_corrida = c.set_index('corrida')[['tarea', 'repeticion', 'costo_usd', 'duracion_s', 'tokens_entrada',
                                          'tokens_salida', 'pasos', 'subagentes', 'rebotes',
                                          'rondas_de_revision', 'escenarios_pasados', 'escenarios']]
    resumen = '\n'.join([
        f'Piloto de Rootshift: {Path(carpeta).name}',
        f"Versión: {', '.join(c.version.unique())}",
        '',
        'Controles',
        controles(c).to_string(),
        '',
        'Por corrida',
        por_corrida.round(2).to_string(),
        f'Costo medio por corrida: {c.costo_usd.mean():.2f} dólares (equivalente a precio de API)',
        '',
        'Ruido entre repeticiones de la misma story (desvío en log; en proporción para el éxito),',
        'junto al del banco y a la mediana de DeepSWE',
        desvios.round(3).to_string(),
        '',
        'Menor efecto detectado en el 80 % de los casos y costo de una comparación (A y B).',
        'Efecto parejo: optimista; efecto variable: con la variación entre tareas de DeepSWE, pesimista.',
        plan.to_string(index=False),
    ]) + '\n'
    SALIDA.mkdir(exist_ok=True)
    (SALIDA / f'piloto_rootshift_{Path(carpeta).name}.txt').write_text(resumen)
    print(resumen, end='')


if __name__ == '__main__':
    main(sys.argv[1], dict(par.split('=', 1) for par in sys.argv[2:]))
