"""Comparaciones A/A y efectos plantados con 3 y 6 tareas, como en la demostración con Rootshift.

Usa solo las configuraciones de desarrollo de DeepSWE (division_deepswe.py), con las mismas funciones
que aa_deepswe.py. Cada informe sortea sus propias tareas.
"""
import sys

import numpy as np
import pandas as pd

import aa_deepswe
import deepswe
from division_deepswe import SALIDA as DIVISION
from division_deepswe import cargar_division

SALIDA = aa_deepswe.SALIDA / 'pocas_tareas.txt'
TAREAS = [3, 6]
REPARTOS_AA = 100
REPARTOS_PLANTADOS = 5  # con 10, la corrida pasaba de 15 minutos
REPLICAS = 2000
SEMILLA = 2026
METODOS = {'falso': 'generador', 'falso_rival': 'diferencia de medias', 'falso_agentrial': 'agentrial'}


def intervalos_aa(aa, replicas=REPLICAS, semilla=SEMILLA):
    """Informes A/A con algún fact falso, con el IC 95 % de un bootstrap que sortea configuraciones con
    reposición. No lleva el jackknife de tareas de intervalos.py: acá cada informe sortea sus tareas."""
    rng = np.random.default_rng(semilla)
    informes = aa.groupby(['n_tareas', 'version', 'reparto'], sort=False)[list(METODOS)].any()
    filas = []
    for n, x in informes.groupby('n_tareas', sort=False):
        # Todas las configuraciones tienen la misma cantidad de informes: alcanza con promediar sus tasas.
        por_config = x.groupby('version').mean()
        sorteos = rng.integers(len(por_config), size=(replicas, len(por_config)))
        for columna, metodo in METODOS.items():
            tasas = por_config[columna].to_numpy()
            inf, sup = np.percentile(tasas[sorteos].mean(axis=1), [2.5, 97.5])
            filas.append(dict(n_tareas=n, metodo=metodo, estimacion=tasas.mean(), ic95_inf=inf, ic95_sup=sup))
    return pd.DataFrame(filas).set_index(['n_tareas', 'metodo'])


def resumir(df, aa, plantados, veredictos, repartos_aa=REPARTOS_AA, repartos_plantados=REPARTOS_PLANTADOS):
    return '\n'.join([
        f'Desarrollo de DeepSWE: {df.version.nunique()} configuraciones, {" y ".join(map(str, TAREAS))} tareas por '
        f'informe, {repartos_aa} repartos A/A y {repartos_plantados} por efecto plantado, 2 corridas por versión.',
        'Los repartos por efecto plantado se bajaron de 10 a 5 por el tiempo de corrida.',
        'En la tabla del menor efecto detectado, si falta la columna de una cantidad de tareas es que ninguno de los '
        'efectos probados llegó al 80 %.',
        '',
        *aa_deepswe.resumir(df, aa, plantados, ejemplo=[])[:-2],  # sin el título del ejemplo
        '',
        'A/A: informes con al menos un fact falso, con el IC 95 % de un bootstrap de configuraciones '
        f'({REPLICAS} réplicas)',
        intervalos_aa(aa).round(3).to_string(),
        '',
        *aa_deepswe.resumir_veredictos(veredictos),
    ]) + '\n'


def main():
    if not DIVISION.exists():
        sys.exit(f'Falta {DIVISION}. Sin la división no se sabe qué configuraciones son de desarrollo.')
    desarrollo, _ = cargar_division()
    df = deepswe.cargar()
    # Como en aa_deepswe.py: solo las celdas con las cuatro repeticiones.
    df = df[df.groupby(['version', 'tarea']).tarea.transform('size') == 4]
    faltan = set(desarrollo) - set(df.version)
    if faltan:
        sys.exit(f'Configuraciones de desarrollo que no están en los datos: {sorted(faltan)}')
    df = df[df.version.isin(desarrollo)]

    aa_deepswe.rng = np.random.default_rng(SEMILLA)  # las funciones de aa_deepswe usan ese generador global
    aa, plantados, _, _, veredictos = aa_deepswe.correr(
        df, tareas=TAREAS, repartos_aa=REPARTOS_AA, repartos_plantados=REPARTOS_PLANTADOS, por_orden=False)
    resumen = resumir(df, aa, plantados, veredictos)
    SALIDA.write_text(resumen, encoding='utf-8')
    print(resumen, end='')


if __name__ == '__main__':
    main()
