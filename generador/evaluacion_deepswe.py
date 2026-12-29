"""Evaluación con una mitad de DeepSWE, según PLAN-DEEPSWE.md.

    PYTHONUTF8=1 python evaluacion_deepswe.py desarrollo   # el ensayo, las veces que haga falta
    PYTHONUTF8=1 python evaluacion_deepswe.py prueba       # la evaluación, una sola vez

No tiene cálculos propios: filtra las configuraciones de esa mitad y usa aa_deepswe.py, intervalos.py,
tamano.py y aa_pocas_tareas.py tal como están. Con `prueba` se niega a correr si ya hay resultados, si el
código congelado cambió o si el plan no está en un commit.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import aa_deepswe
import aa_pocas_tareas
import deepswe
import intervalos
import tamano
from division_deepswe import SALIDA as DIVISION
from division_deepswe import cargar_division
from formato import METRICAS
from sensibilidad_banco import MARGENES

AQUI = Path(__file__).parent
SEMILLA = 2026
ETIQUETA = 'generador-congelado'
# Lo que define la evaluación tiene que ser igual al de la etiqueta.
CONGELADOS = ['generador.py', 'rivales.py', 'formato.py', 'deepswe.py', 'aa_deepswe.py', 'aa_pocas_tareas.py',
              'intervalos.py', 'potencia.py', 'tamano.py', 'division_deepswe.py', 'division_deepswe.json']
# Lo que se escribió después de la etiqueta tiene que estar en un commit, sin cambios sueltos.
REGISTRADOS = ['PLAN-DEEPSWE.md', 'evaluacion_deepswe.py']


def carpeta(mitad):
    return AQUI / 'resultados' / f'deepswe_{mitad}'


def git(*argumentos):
    return subprocess.run(['git', *argumentos], cwd=AQUI, capture_output=True, text=True)


def problemas(mitad, salida):
    """Motivos para no correr. El ensayo solo exige que los datos sean los de la división."""
    lista = []
    if hashlib.sha256(deepswe.RUTA.read_bytes()).hexdigest() != json.loads(
            DIVISION.read_text(encoding='utf-8'))['sha256_trials']:
        lista.append('trials.json no es el archivo con que se hizo la división')
    if mitad == 'prueba':
        if (salida / 'resumen.txt').exists():
            lista.append(f'ya hay resultados en {salida}: la mitad de prueba se usa una sola vez')
        if git('diff', '--quiet', ETIQUETA, '--', *CONGELADOS).returncode:
            lista.append(f'el código congelado no es el de la etiqueta {ETIQUETA}')
        if (git('ls-files', '--error-unmatch', *REGISTRADOS).returncode
                or git('diff', '--quiet', 'HEAD', '--', *REGISTRADOS).returncode):
            lista.append('el plan o este script no están en un commit')
    return lista


def elegir(df, configuraciones):
    """Las corridas de esas configuraciones, solo en las celdas con las cuatro repeticiones."""
    faltan = set(configuraciones) - set(df.version)
    if faltan:
        raise ValueError(f'Configuraciones que no están en los datos: {sorted(faltan)}')
    df = df[df.version.isin(configuraciones)]
    return df[df.groupby(['version', 'tarea']).tarea.transform('size') == 4]


def formula(df, plantados):
    """Detección que predice la fórmula contra la observada (la validación de tamano.py)."""
    df = df.copy()
    for m, tipo in METRICAS.items():
        if tipo == 'log':
            df[m] = np.log(df[m].where(df[m] > 0))
    ruido = df.groupby(['version', 'tarea'])[list(METRICAS)].var().groupby('version').mean()
    rng = np.random.default_rng(SEMILLA)
    azar = {n: tamano.sorteos(n, rng) for n in [15, df.tarea.nunique()]}
    tabla = tamano.validar_formula(df, ruido, plantados, azar)
    error = (tabla.observado - tabla.predicho).abs()
    return '\n'.join([
        'Detección observada contra la que predice la fórmula',
        tabla.round(3).to_string(index=False),
        f'Diferencia absoluta media: {error.mean():.3f}',
        'Por métrica: ' + '; '.join(f'{m} {v:.3f}' for m, v in error.groupby(tabla.metrica).mean().items()),
    ])


def principales(tabla):
    """Las dos medidas principales, en el A/A equilibrado, con el criterio de la sección 4.7."""
    t = tabla[tabla.medida.isin(['informes con algún fact falso', 'cobertura'])
              & tabla.grupo.str.startswith('A/A equilibrado')]
    t = t.assign(resultado=t.criterio.fillna('').replace('', 'cumple'))
    return t[['medida', 'grupo', 'estimacion', 'ic95_inf', 'ic95_sup', 'resultado']].round(3)


def sensibilidad(salida):
    """Los facts con márgenes de la mitad y del doble (sección 4.4). El margen cambia solo las equivalencias."""
    informes = intervalos.Informes(salida)
    filas = []
    for nombre, (puntos, relativo) in MARGENES.items():
        # Con el margen de 10 %, el redondeo deja al efecto plantado de 10 % apenas por debajo del margen: no
        # cuenta como mayor. El 1e-12 hace que con los otros márgenes pase lo mismo.
        informes.margen = np.array([np.log(1 + relativo) + 1e-12 if t == 'log' else puntos
                                    for t in METRICAS.values()])
        diferencia, equivalencia, falso, cubre = informes.generador(np.ones(informes.n_tareas))
        medidas = informes.medidas(diferencia, equivalencia, falso, cubre)
        for medida in ['informes con algún fact falso', 'equivalencias', 'equivalencias falsas']:
            x, entra, grupo = medidas[medida]
            por_grupo = pd.Series(x[entra].astype(float)).groupby(grupo[entra], sort=False).mean()
            if medida == 'equivalencias falsas':
                por_grupo = pd.Series({'el peor de los efectos plantados': por_grupo.max()})
            filas += [dict(margen=nombre, medida=medida, grupo=g, valor=v) for g, v in por_grupo.items()]
    tabla = pd.DataFrame(filas).pivot(index=['medida', 'grupo'], columns='margen', values='valor')[list(MARGENES)]
    return '\n'.join(['Sensibilidad al margen: mitad (±5 % y ±2,5 puntos), base (±10 % y ±5) y doble (±20 % y ±10)',
                      tabla.round(3).to_string()])


def parte_principal(df, salida):
    """113 y 15 tareas: aa_deepswe.py, intervalos.py y la fórmula de tamano.py."""
    pd.set_option('display.width', 200)
    aa_deepswe.rng = np.random.default_rng(SEMILLA)
    aa, plantados, diferencias, tareas, veredictos = aa_deepswe.correr(df)
    aa.to_csv(salida / 'aa.csv', index=False)
    plantados.to_csv(salida / 'plantados.csv', index=False)
    veredictos.to_csv(salida / 'veredictos.csv', index=False)
    np.savez_compressed(salida / 'diferencias.npz', d=diferencias, tareas=np.array(tareas),
                        metricas=np.array(list(METRICAS)))

    intervalos.SALIDA, intervalos.rng = salida, np.random.default_rng(SEMILLA)
    intervalos.main()  # escribe intervalos.csv e intervalos.txt
    return '\n'.join([
        'Medidas principales y criterios',
        principales(pd.read_csv(salida / 'intervalos.csv')).to_string(index=False),
        '',
        *aa_deepswe.resumir(df, aa, plantados, ejemplo=[])[:-2],  # sin el título del ejemplo
        '',
        *aa_deepswe.resumir_veredictos(veredictos),
        '',
        formula(df, plantados),
        '',
        sensibilidad(salida),
    ]) + '\n'


def parte_pocas_tareas(df, mitad):
    """3 y 6 tareas: aa_pocas_tareas.py."""
    pd.set_option('display.width', 200)
    aa_deepswe.rng = np.random.default_rng(aa_pocas_tareas.SEMILLA)
    aa, plantados, _, _, veredictos = aa_deepswe.correr(
        df, tareas=aa_pocas_tareas.TAREAS, repartos_aa=aa_pocas_tareas.REPARTOS_AA,
        repartos_plantados=aa_pocas_tareas.REPARTOS_PLANTADOS, por_orden=False)
    texto = aa_pocas_tareas.resumir(df, aa, plantados, veredictos)
    return texto.replace('Desarrollo de DeepSWE', f'{mitad.capitalize()} de DeepSWE', 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('mitad', choices=['desarrollo', 'prueba'])
    mitad = parser.parse_args().mitad
    salida = carpeta(mitad)
    motivos = problemas(mitad, salida)
    if motivos:
        sys.exit('No se corre:\n' + '\n'.join(f'- {m}' for m in motivos))

    df = elegir(deepswe.cargar(), dict(zip(['desarrollo', 'prueba'], cargar_division()))[mitad])
    salida.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as procesos:
        principal = procesos.submit(parte_principal, df, salida)
        pocas = procesos.submit(parte_pocas_tareas, df, mitad)
        principal, pocas = principal.result(), pocas.result()
    commit = git('rev-parse', '--short', 'HEAD').stdout.strip()
    (salida / 'pocas_tareas.txt').write_text(pocas, encoding='utf-8')
    # Al final: su existencia marca que la evaluación terminó.
    (salida / 'resumen.txt').write_text(
        f'DeepSWE, mitad de {mitad}. Commit {commit}, semilla {SEMILLA}.\n\n{principal}', encoding='utf-8')
    print(f'Resultados en {salida}')


if __name__ == '__main__':
    main()
