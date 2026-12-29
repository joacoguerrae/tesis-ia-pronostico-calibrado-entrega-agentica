"""Componentes de la variabilidad en el experimento final del banco (sección 4.7 de la tesis).

Para cada comparación de A con otra versión, y en log, una corrida se descompone en
    promedio de la versión + tarea + interacción entre tarea y versión + repetición.
Los tres desvíos se estiman por el método de los momentos (el del ANOVA de dos factores):
- repetición: varianza entre corridas de una misma versión y tarea, promediada entre tareas y versiones;
- interacción: varianza entre tareas de la diferencia entre versiones, menos lo que explica la repetición.
  Esa resta es s_tau^2, la variación del efecto que usa potencia.py. Cada versión aporta la mitad;
- tareas: varianza entre tareas del promedio de las dos versiones, menos lo que explican la repetición y
  la interacción.
La diferencia promedio entre versiones no entra: es el efecto que miden los facts.

Una estimación negativa se informa como 0, pero el error se calcula sin recortar: si no, una
interacción estimada en 0 quedaría con un intervalo de 0 a 0. Los intervalos salen de un jackknife que saca al azar 3 de
las 15 tareas, como en el resto de la evaluación.

    PYTHONUTF8=1 python variabilidad.py ../banco/corridas/final
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import claude_code
from formato import METRICAS
from potencia import efecto_minimo, sorteos

SALIDA = Path(__file__).parent / 'resultados'
CONTINUAS = [m for m, tipo in METRICAS.items() if tipo == 'log']
COMPONENTES = ['tareas', 'interaccion', 'repeticion']
SEMILLA, SACADAS, SUBCONJUNTOS = 2026, 3, 1000


def matriz(df, version, metrica):
    """tareas × repeticiones, en log."""
    x = df[df.version == version].pivot(index='tarea', columns='repeticion', values=metrica).sort_index()
    if x.isna().any().any():
        raise ValueError(f'{version}, {metrica}: faltan corridas')
    return np.log(x.to_numpy(float))


def componentes(a, b):
    """Varianzas de tareas, interacción (por versión) y repetición, sin recortar en 0."""
    r = a.shape[1]
    rep = (a.var(axis=1, ddof=1).mean() + b.var(axis=1, ddof=1).mean()) / 2
    ma, mb = a.mean(axis=1), b.mean(axis=1)
    tau2 = (mb - ma).var(ddof=1) - 2 * rep / r
    tareas = ((ma + mb) / 2).var(ddof=1) - rep / (2 * r) - tau2 / 4
    return np.array([tareas, tau2 / 2, rep])


def partes(c):
    c = np.clip(c, 0, None)
    return c / c.sum()


def p_interaccion(a, b):
    """Test F de que el efecto es el mismo en todas las tareas."""
    n, r = a.shape
    rep = (a.var(axis=1, ddof=1).mean() + b.var(axis=1, ddof=1).mean()) / 2
    f = (b.mean(axis=1) - a.mean(axis=1)).var(ddof=1) * r / 2 / rep
    return stats.f(n - 1, 2 * n * (r - 1)).sf(f)


def error(a, b, medida, rng):
    n = len(a)
    v = []
    for _ in range(SUBCONJUNTOS):
        s = rng.permutation(n)[SACADAS:]
        v.append(medida(componentes(a[s], b[s])))
    return np.sqrt((n - SACADAS) / SACADAS * np.var(v, axis=0))


def tabla(df, versiones, a='A'):
    rng = np.random.default_rng(SEMILLA)
    filas = []
    for v in versiones:
        for m in CONTINUAS:
            x, y = matriz(df, a, m), matriz(df, v, m)
            c = componentes(x, y)
            p, e = partes(c), error(x, y, lambda c: c / c.sum(), rng)
            filas.append(dict(version=v, metrica=m, **dict(zip(COMPONENTES, p)),
                              **{f'{k}_inf': max(q - 1.96 * s, 0) for k, q, s in zip(COMPONENTES, p, e)},
                              **{f'{k}_sup': min(q + 1.96 * s, 1) for k, q, s in zip(COMPONENTES, p, e)},
                              s_eps=np.sqrt(c[2]), s_tau=np.sqrt(max(2 * c[1], 0)), p=p_interaccion(x, y)))
    t = pd.DataFrame(filas)
    t['q'] = stats.false_discovery_control(t.p)
    return t


def minimos(t, tareas=(15, 30), repeticiones=(3, 5, 10)):
    """Menor efecto detectable en el 80 % de los casos con el ruido y la interacción de cada comparación."""
    rng = np.random.default_rng(SEMILLA)
    azar = {n: sorteos(n, rng) for n in tareas}
    filas = []
    for f in t.itertuples():
        fila = dict(version=f.version, metrica=f.metrica)
        for n in tareas:
            for r in repeticiones:
                e = efecto_minimo(np.sqrt(f.s_tau ** 2 + 2 * f.s_eps ** 2 / r), n, azar[n])
                fila[f'{n}x{r}'] = 100 * (np.exp(e) - 1)
        filas.append(fila)
    return pd.DataFrame(filas)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('carpeta')
    p.add_argument('--salida', default=SALIDA / 'variabilidad.txt')
    args = p.parse_args()
    df = claude_code.cargar(args.carpeta)[0]
    t = tabla(df, [v for v in sorted(df.version.unique()) if v != 'A'])
    pd.set_option('display.width', 220)
    ver = t[['version', 'metrica']].copy()
    for k in COMPONENTES:
        ver[k] = [f'{100 * a:.0f} % [{100 * b:.0f} a {100 * c:.0f}]' for a, b, c in zip(t[k], t[k + '_inf'], t[k + '_sup'])]
    ver = ver.assign(s_eps=t.s_eps.round(3), s_tau=t.s_tau.round(3), q=t.q.map('{:.4f}'.format))
    texto = '\n'.join([
        f'Corridas: {len(df)}. Parte de la varianza de una corrida, en log, que viene de cada fuente [IC 95 %].',
        's_eps: desvío entre corridas de la misma versión y tarea. s_tau: desvío del efecto entre tareas.',
        'q: test de que el efecto es el mismo en todas las tareas, con Benjamini-Hochberg entre los 25.', '',
        ver.to_string(index=False), '',
        'Menor efecto detectable en el 80 % de los casos, en %, con tareas x corridas por versión',
        minimos(t).round(0).astype({f'{n}x{r}': int for n in (15, 30) for r in (3, 5, 10)}).to_string(index=False), ''])
    Path(args.salida).write_text(texto, encoding='utf-8', newline='\n')
    print(texto)


if __name__ == '__main__':
    main()
