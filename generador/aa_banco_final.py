"""A/A y efectos plantados con las corridas nuevas del banco (banco/PLAN-AA.md).

Parte las 10 corridas de A de cada tarea en 5 contra 5, el diseño de las comparaciones reales, y
aplica el generador congelado y los dos rivales:
- corte fijo: rondas impares contra pares, un informe que se muestra entero;
- corte equilibrado (principal): de cada par de rondas seguidas (1 y 2, 3 y 4...), una corrida al
  azar va a cada grupo, muchas veces;
- corte temporal: rondas 1 a 5 contra 6 a 10, y pendiente por ronda, como prueba de estrés;
- efectos plantados en el corte equilibrado, y efectos opuestos en dos métricas.

Los cortes reparten siempre las mismas 150 corridas, así que no son independientes: más cortes sacan
el azar del reparto, no el de las corridas. Los intervalos salen de un jackknife que saca al azar el
20 % de las tareas, como prevé la sección 4.7 para el banco.

    PYTHONUTF8=1 python aa_banco_final.py ../banco/corridas/aa-banco
"""
import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import aa_deepswe
import claude_code
from formato import METRICAS
from generador import comparar, diferencias_por_tarea, veredicto
from intervalos import Informes
from potencia import potencia, sorteos

SALIDA = Path(__file__).parent / 'resultados'
SEMILLA = 2912
TAREAS, REPETICIONES = 15, 10
CORTES_AA, CORTES_PLANTADOS = 1000, 200
SACADAS, SUBCONJUNTOS = 3, 500  # el 20 % de 15 tareas
PROCESOS = 4
CONTINUAS = [m for m, tipo in METRICAS.items() if tipo == 'log']
NULO = {m: 0.0 for m in METRICAS}


def revisar(df):
    """Las condiciones del plan: 15 tareas × 10 corridas de A, con el modelo declarado y sin tocar el banco."""
    problemas = []
    if set(df.version) != {'A'}:
        problemas.append(f'versiones {sorted(set(df.version))}')
    if df.tarea.nunique() != TAREAS:
        problemas.append(f'{df.tarea.nunique()} tareas')
    esperadas = set(range(1, REPETICIONES + 1))
    for t, g in df.groupby('tarea'):
        if set(g.repeticion) != esperadas or len(g) != REPETICIONES:
            problemas.append(f'{t}: repeticiones {sorted(g.repeticion)}')
    if not df.modelo_ok.all():
        problemas.append('otro modelo o sin telemetría: ' + ', '.join(df.corrida[~df.modelo_ok.astype(bool)]))
    if df.toco_banco.any():
        problemas.append('tocó el banco: ' + ', '.join(df.corrida[df.toco_banco.astype(bool)]))
    if df.claude_code.nunique() != 1:
        problemas.append(f'versiones de Claude Code {sorted(set(df.claude_code))}')
    return problemas


def partir(x, corte, rng=None):
    x = x.copy()
    r = x.repeticion.to_numpy()
    if corte == 'fijo':
        en_a = r % 2 == 1
    elif corte == 'temporal':
        en_a = r <= REPETICIONES // 2
    else:
        tareas = {t: i for i, t in enumerate(sorted(x.tarea.unique()))}
        sorteo = rng.random((len(tareas), REPETICIONES // 2)) < 0.5  # si la primera del par va a A
        en_a = (r % 2 == 1) == sorteo[x.tarea.map(tareas).to_numpy(), (r - 1) // 2]
    x['version'] = np.where(en_a, 'A', 'B')
    return x


def trabajo(argumentos):
    """Un bloque de informes: A/A (sin efecto), un efecto plantado o dos opuestos. Cada bloque tiene su
    semilla, así el resultado no depende de cuántos procesos haya."""
    x, efectos, cortes, semilla = argumentos
    rng = np.random.default_rng([SEMILLA, *semilla])
    aa_deepswe.rng = rng  # plantar() usa el generador de números de su módulo
    filas, veredictos, diferencias = [], [], []
    for i in range(cortes):
        y, real = partir(x, 'equilibrado', rng), dict(NULO)
        for m, tamano in efectos:
            y, real[m] = aa_deepswe.plantar(y, m, tamano)
        f, v = aa_deepswe.evaluar(y, real, corte=i)
        filas += f
        veredictos.append(v)
        if not efectos or len(efectos) == 1:
            diferencias.append(diferencias_por_tarea(y, 'A', 'B')[list(METRICAS)].to_numpy().T)
    return pd.DataFrame(filas), pd.DataFrame(veredictos), np.array(diferencias), [real[m] for m in METRICAS]


def recalculador(d, real):
    """El recálculo rápido de intervalos.py, con las diferencias por tarea de estos cortes."""
    inf = Informes.__new__(Informes)
    inf.valida = (~np.isnan(d)).astype(float)
    inf.d = np.nan_to_num(d)
    inf.n_tareas = d.shape[2]
    inf.real = np.tile(real, (len(d), 1))
    inf.margen = np.array([aa_deepswe.MARGEN[t] for t in METRICAS.values()])
    return inf


def error_por_tareas(d, real, medida, rng):
    """Error estándar de una medida por el jackknife de tareas."""
    inf, n = recalculador(d, real), d.shape[2]
    valores = []
    for _ in range(SUBCONJUNTOS):
        peso = np.ones(n)
        peso[rng.choice(n, SACADAS, replace=False)] = 0
        valores.append(medida(*inf.generador(peso)))
    return np.sqrt((n - SACADAS) / SACADAS * np.var(valores))


def intervalo(estimacion, error):
    return f'{estimacion:.3f} [{max(estimacion - 1.96 * error, 0):.3f} a {min(estimacion + 1.96 * error, 1):.3f}]'


def pendientes(x):
    """Pendiente por ronda, en log, con cada tarea centrada en su media."""
    y = np.log(x[CONTINUAS])
    y = y - y.groupby(x.tarea).transform('mean')
    ronda = x.repeticion - x.repeticion.mean()
    n, gl = len(x), len(x) - x.tarea.nunique() - 1
    filas = []
    for m in CONTINUAS:
        b = (ronda * y[m]).sum() / (ronda ** 2).sum()
        ee = np.sqrt(((y[m] - b * ronda) ** 2).sum() / gl / (ronda ** 2).sum())
        filas.append(dict(metrica=m, pendiente=b, p=2 * stats.t(gl).sf(abs(b) / ee)))
    return pd.DataFrame(filas)


def textos(x, a='A', b='B'):
    f = comparar(x, a, b)
    v = veredicto(f, a, b)
    return ['- ' + t for t in f.texto] + [f"- Eficiencia: {v['veredicto']}. Guarda: {v['guarda']}."]


def analizar(df, cortes_aa=CORTES_AA, cortes_plantados=CORTES_PLANTADOS, procesos=PROCESOS):
    x = df[['corrida', 'version', 'tarea', 'repeticion', *METRICAS]].reset_index(drop=True)
    rng = np.random.default_rng(SEMILLA)
    lineas = [f'Corridas: {len(x)}. Resueltas: {int(x.exito.sum())}. Costo: {x.costo_usd.sum():.2f} dólares.', '']

    lineas += ['--- 1. Corte fijo: rondas impares (A) contra pares (B) ---', *textos(partir(x, 'fijo')), '']

    # Los bloques van a procesos aparte. Son iguales con cualquier cantidad de procesos.
    bloque = 100
    pedidos = [(x, [], min(bloque, cortes_aa - i), (0, i)) for i in range(0, cortes_aa, bloque)]
    n_aa = len(pedidos)
    pedidos += [(x, [e], cortes_plantados, (1, k)) for k, e in enumerate(aa_deepswe.EFECTOS)]
    opuestos = [(a, b, t) for a, b in aa_deepswe.OPUESTOS for t in aa_deepswe.TAMANOS_OPUESTOS]
    pedidos += [(x, [(a, 1 / (1 + t) - 1), (b, t)], cortes_plantados, (2, k)) for k, (a, b, t) in enumerate(opuestos)]
    with ProcessPoolExecutor(procesos) as grupo:
        hechos = list(grupo.map(trabajo, pedidos))
    aa, plantados, dobles = hechos[:n_aa], hechos[n_aa:n_aa + len(aa_deepswe.EFECTOS)], hechos[-len(opuestos):]

    filas = pd.concat([h[0].assign(corte=h[0].corte + i * bloque) for i, h in enumerate(aa)])
    ver = pd.concat([h[1] for h in aa])
    d = np.concatenate([h[2] for h in aa])
    nulo = np.zeros(len(METRICAS))
    iguales = (recalculador(d, nulo).generador(np.ones(TAREAS))[2]
               == filas.pivot(index='corte', columns='metrica', values='falso')[list(METRICAS)].to_numpy(bool)).all()
    cont = [list(METRICAS).index(m) for m in CONTINUAS]
    por_informe = filas.groupby('corte')[['falso', 'falso_rival', 'falso_agentrial']].any().mean()
    cobertura = filas[filas.metrica.isin(CONTINUAS)].cubre.mean()
    e_falso = error_por_tareas(d, nulo, lambda dif, eq, falso, cubre: falso.any(axis=1).mean(), rng)
    e_cob = error_por_tareas(d, nulo, lambda dif, eq, falso, cubre: cubre[:, cont].mean(), rng)
    lineas += [f'--- 2. Corte equilibrado ({cortes_aa} cortes) ---',
               f'Informes con algún fact falso: {intervalo(por_informe.falso, e_falso)}',
               f'  diferencia de medias: {por_informe.falso_rival:.3f}; agentrial: {por_informe.falso_agentrial:.3f}',
               f'Cobertura del IC 95 % en las cinco métricas continuas: {intervalo(cobertura, e_cob)}',
               f'Supera el nivel nominal: {"sí" if por_informe.falso - 1.96 * e_falso > 0.05 else "no"}. '
               f'Cubre menos de lo declarado: {"sí" if cobertura + 1.96 * e_cob < 0.95 else "no"}.',
               f'Veredictos de eficiencia falsos: {ver.falso.mean():.3f} (plataformas: {ver.falso_rival.mean():.3f}). '
               f'Guardas falsas: {ver.guarda_falsa.mean():.3f}.',
               'Estado de cada fact:',
               (filas.groupby('metrica', sort=False).estado.value_counts(normalize=True).unstack(fill_value=0)
                .round(3).to_string()),
               f'Comprobación: el recálculo del jackknife {"coincide" if iguales else "NO COINCIDE"} con el generador.', '']

    t = partir(x, 'temporal')
    lineas += ['--- 3. Corte temporal: rondas 1 a 5 (A) contra 6 a 10 (B) ---', *textos(t),
               'Pendiente por ronda, en log:', pendientes(x).round(4).to_string(index=False), '']

    ruido = np.sqrt(np.log(x[CONTINUAS]).groupby(x.tarea).var().mean())
    azar = sorteos(TAREAS, rng)
    tabla = []
    for (m, tamano), (f, v, dp, real) in zip(aa_deepswe.EFECTOS, plantados):
        k = list(METRICAS).index(m)
        g = f[f.metrica == m]
        potencia_obs = ((g.estado == 'diferencia') & ~g.falso.astype(bool)).mean()
        e = error_por_tareas(dp, real, lambda dif, eq, falso, cubre: (dif & ~falso)[:, k].mean(), rng)
        rival, otro = ((g.estado_rival == 'diferencia') & ~g.falso_rival.astype(bool)).mean(), \
            ((g.estado_agentrial == 'diferencia') & ~g.falso_agentrial.astype(bool)).mean()
        predicha = potencia(np.log1p(tamano), ruido[m] * np.sqrt(2 / (REPETICIONES // 2)), TAREAS, azar) \
            if m in CONTINUAS else np.nan
        tabla.append(dict(metrica=m, tamano=tamano, potencia=intervalo(potencia_obs, e), predicha=predicha,
                          medias=rival, agentrial=otro, cobertura=g.cubre.mean(),
                          equiv_falsa=((g.estado == 'equivalencia') & g.falso.astype(bool)).mean(),
                          veredicto_ok=v.acierto.mean() if m in CONTINUAS else np.nan,
                          veredicto_falso=v.falso.mean(), guarda_falsa=v.guarda_falsa.mean(),
                          detectado=potencia_obs >= 0.8))
    tabla = pd.DataFrame(tabla)
    minimo = tabla[tabla.detectado].groupby('metrica').tamano.min().reindex(METRICAS)
    lineas += [f'--- 4. Efectos plantados ({cortes_plantados} cortes por efecto) ---',
               'Ruido entre corridas de una tarea (desvío, en log):', ruido.round(3).to_string(), '',
               tabla.drop(columns='detectado').round(3).to_string(index=False), '',
               'Menor efecto probado que se detecta en al menos el 80 % de los cortes (vacío: ninguno):',
               minimo.to_string(), '']

    filas_op = [dict(mejora=a, empeora=b, tamano=t, trade_off=h[1].acierto.mean(), falso=h[1].falso.mean(),
                     acierto_plataformas=h[1].acierto_rival.mean(), falso_plataformas=h[1].falso_rival.mean())
                for (a, b, t), h in zip(opuestos, dobles)]
    lineas += ['--- 5. Efectos opuestos (correcto: trade-off) ---',
               pd.DataFrame(filas_op).round(3).to_string(index=False), '']
    return '\n'.join(lineas)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('carpeta')
    p.add_argument('--salida', default=SALIDA / 'aa_banco_final.txt')
    p.add_argument('--procesos', type=int, default=PROCESOS)
    args = p.parse_args()
    plan = json.loads((Path(args.carpeta) / 'plan.json').read_text(encoding='utf-8'))['plan']
    faltan = [c['id'] for c in plan if not (Path(args.carpeta) / c['id'] / 'corrida.json').exists()]
    if faltan:
        raise SystemExit(f'Faltan {len(faltan)} corridas. El plan pide no analizar hasta que estén todas.')
    df = claude_code.cargar(args.carpeta)[0]
    problemas = revisar(df)
    if problemas:
        raise SystemExit('No se analiza:\n  ' + '\n  '.join(problemas))
    pd.set_option('display.width', 220)
    t0 = time.time()
    texto = analizar(df, procesos=args.procesos)
    Path(args.salida).write_text(texto, encoding='utf-8', newline='\n')
    print(texto)
    print(f'({time.time() - t0:.0f} s)')


if __name__ == '__main__':
    main()
