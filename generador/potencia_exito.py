"""Menor efecto detectable en la tasa de éxito según el tamaño del banco.

Usa la fórmula de potencia.py. En el éxito, el ruido entre corridas de una tarea
que se resuelve con probabilidad p tiene varianza p(1 - p), así que la diferencia
por tarea entre dos versiones con r corridas cada una tiene varianza
s_tau^2 + 2 p (1 - p) / r. Se calcula con el efecto parejo entre tareas
(s_tau = 0) y con el efecto variable que se midió en DeepSWE (s_tau = 0,107,
mediana de los pares de esfuerzo contiguo en resultados/tamano.txt).

Supone que todas las tareas tienen éxito intermedio (p). Una tarea que se resuelve
siempre, o nunca, da diferencia 0 y no aporta información. En DeepSWE la fórmula
sobreestima la detección del éxito en 5,7 puntos (resultados/tamano.txt), así que
estos valores son una cota optimista.

    python potencia_exito.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from potencia import efecto_minimo, sorteos

SALIDA = Path(__file__).parent / 'resultados'
TAU_DEEPSWE = 0.107
TASAS = [0.5, 0.8]
TAREAS = [10, 15, 20, 30, 60, 113]
REPETICIONES = [5, 10]
MARGEN = 0.05  # margen de equivalencia del éxito en generador.py
OBJETIVOS = [0.05, 0.10, 0.20]


def menor_efecto(p, n, r, tau, azar):
    return efecto_minimo(np.sqrt(tau ** 2 + 2 * p * (1 - p) / r), n, azar[n])


def tabla(azar):
    filas = []
    for escenario, tau in [('efecto parejo', 0.0), ('efecto variable', TAU_DEEPSWE)]:
        for n in TAREAS:
            for r in REPETICIONES:
                fila = dict(escenario=escenario, tareas=n, repeticiones=r, corridas=2 * n * r)
                for p in TASAS:
                    fila[f'éxito {p:.0%}'] = round(100 * menor_efecto(p, n, r, tau, azar), 1)
                filas.append(fila)
    return pd.DataFrame(filas)


def tareas_necesarias(objetivo, p, r, tau, rng, maximo=1000):
    """Menor cantidad de tareas con la que el efecto mínimo detectable queda en el objetivo o por debajo."""
    bajo, alto = 2, maximo
    if menor_efecto(p, alto, r, tau, {alto: sorteos(alto, rng)}) > objetivo:
        return None
    while bajo < alto:
        medio = (bajo + alto) // 2
        if menor_efecto(p, medio, r, tau, {medio: sorteos(medio, rng)}) <= objetivo:
            alto = medio
        else:
            bajo = medio + 1
    return alto


def main():
    rng = np.random.default_rng(2026)
    azar = {n: sorteos(n, rng) for n in TAREAS}
    t = tabla(azar)

    necesarias = []
    for objetivo in OBJETIVOS:
        for r in REPETICIONES:
            for p in TASAS:
                n = tareas_necesarias(objetivo, p, r, TAU_DEEPSWE, np.random.default_rng(2026))
                necesarias.append(dict(objetivo_puntos=round(100 * objetivo), repeticiones=r,
                                       exito=f'{p:.0%}', tareas=n, corridas=None if n is None else 2 * n * r))
    necesarias = pd.DataFrame(necesarias)

    texto = [
        'Menor efecto en el éxito detectado en al menos 80 % de los casos, en puntos',
        '(test t pareado y Benjamini-Hochberg entre seis métricas, como en generador.py).',
        f'Todas las tareas con éxito intermedio; efecto variable con s_tau = {TAU_DEEPSWE} (DeepSWE).',
        'Cota optimista: en DeepSWE la fórmula sobreestima la detección del éxito en 5,7 puntos.',
        '',
        t.to_string(index=False),
        '',
        f'Tareas con éxito intermedio necesarias para detectar un efecto dado (efecto variable; margen = {MARGEN:.0%})',
        '',
        necesarias.to_string(index=False),
    ]
    SALIDA.mkdir(exist_ok=True)
    (SALIDA / 'potencia_exito.txt').write_text('\n'.join(texto) + '\n', encoding='utf-8')
    print('\n'.join(texto))


if __name__ == '__main__':
    main()
