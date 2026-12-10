"""A/A del banco simulado con el ruido real de sus corridas.

No corre ningún agente. Toma las corridas que ya hay en el banco y, en cada celda
(experimento, versión, tarea), le resta a cada corrida la media de la celda, en
log. Esos residuos son el ruido entre corridas, con su correlación entre métricas
y sus colas. Con ellos arma bancos ficticios de una sola versión y reparte las
corridas de cada tarea en dos grupos. A cada corte le aplica la regla del
generador: test t pareado, Benjamini-Hochberg entre seis métricas (el éxito,
saturado en el banco, entra con p = 1) y cobertura del IC 95 %.

Responde cuatro preguntas:
1. Con cuánta precisión estima un banco la tasa de facts falsos, según su tamaño.
2. Qué ven el corte al azar y el corte temporal cuando hay deriva en el tiempo.
3. Qué pasa con tareas de ruido muy distinto y con colas pesadas.
4. Qué dan el A/A y la pendiente por ronda sobre las corridas reales.

    PYTHONUTF8=1 python aa_banco.py   # unos minutos

El A/A sobre corridas reales usa datos de desarrollo: sirve como diagnóstico, no
como evaluación.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

import claude_code

BANCO = Path(__file__).parent.parent / 'banco' / 'corridas'
SALIDA = Path(__file__).parent / 'resultados'
EXPERIMENTOS = ['piloto-8-tareas', 'a-vs-b-haiku', 'calibracion-t09-t11', 'calibracion-t09-t11-b']
CONTINUAS = ['costo_usd', 'tokens_entrada', 'tokens_salida', 'pasos', 'duracion_s']
ALFA = 0.05
rng = np.random.default_rng(2026)


def corridas_log():
    """Corridas de los experimentos, con las métricas continuas en log."""
    partes = []
    for e in EXPERIMENTOS:
        r = claude_code.cargar(BANCO / e)
        df = r[0] if isinstance(r, tuple) else r
        partes.append(df.assign(experimento=e))
    df = pd.concat(partes, ignore_index=True)
    x = df[['experimento', 'version', 'tarea', 'repeticion', 'exito'] + CONTINUAS].copy()
    for m in CONTINUAS:
        x[m] = np.log(x[m])
    return x


def residuos(x):
    """Desvío de cada corrida respecto de la media de su celda, corregido por grados de libertad."""
    g = x.groupby(['experimento', 'version', 'tarea'])
    k = g[CONTINUAS[0]].transform('size')
    res = (x[CONTINUAS] - g[CONTINUAS].transform('mean')).mul(np.sqrt(k / (k - 1)), axis=0)
    return res.dropna()


def bh_rechaza(p):
    """p: (..., m). Si Benjamini-Hochberg rechaza alguna hipótesis a nivel ALFA."""
    m = p.shape[-1]
    ps = np.sort(p, axis=-1)
    return (ps <= ALFA * np.arange(1, m + 1) / m).any(axis=-1)


def informes(X, cortes, mitad):
    """X: (n, R, M). cortes: (S, n, R), con `mitad` True por tarea.

    Devuelve, por corte, si hay algún fact falso, y por corte y métrica, si el
    test rechaza sin corregir y si el IC 95 % cubre el cero.
    """
    g1 = np.einsum('snr,nrm->snm', cortes, X) / mitad
    g2 = np.einsum('snr,nrm->snm', ~cortes, X) / (X.shape[1] - mitad)
    d = g1 - g2
    n = X.shape[0]
    t = d.mean(1) / (d.std(1, ddof=1) / np.sqrt(n))
    p = 2 * stats.t(n - 1).sf(np.abs(t))
    p6 = np.concatenate([p, np.ones((p.shape[0], 1))], axis=1)  # el éxito saturado
    cubre = np.abs(t) <= stats.t(n - 1).ppf(1 - ALFA / 2)
    return bh_rechaza(p6), p < ALFA, cubre


def cortes_al_azar(S, n, R, mitad):
    orden = np.argsort(rng.random((S, n, R)), axis=2)
    c = np.zeros((S, n, R), bool)
    np.put_along_axis(c, orden[:, :, :mitad], True, axis=2)
    return c


def corte_temporal(n, R, mitad):
    c = np.zeros((1, n, R), bool)
    c[:, :, :mitad] = True
    return c


def un_banco(E, n, R, S=200, deriva=0.0, temporal=False, escala_sd=0.0, colas=None):
    """Arma un banco de n tareas × R corridas con residuos reales y lo evalúa."""
    X = E[rng.integers(0, len(E), (n, R))]
    if colas:  # multiplica cada corrida por un factor t de Student con varianza 1
        X = X * np.abs(rng.standard_t(colas, (n, R, 1)) / np.sqrt(colas / (colas - 2)))
    if escala_sd:  # tareas con ruido muy distinto entre sí
        X = X * np.exp(rng.normal(0, escala_sd, (n, 1, 1)))
    if deriva:  # común a todas las tareas, lineal en la ronda, en costo, tokens de salida y duración
        ronda = (np.arange(R) - (R - 1) / 2) / (R - 1)
        X = X + deriva * ronda[None, :, None] * np.array([1, 0, 1, 0, 1])[None, None, :]
    mitad = R // 2
    c = corte_temporal(n, R, mitad) if temporal else cortes_al_azar(S, n, R, mitad)
    falso, por_metrica, cubre = informes(X, c, mitad)
    return falso.mean(), por_metrica.mean(), cubre.mean()


def resumen(E, nombre, n, R, B=2000, **kw):
    r = np.array([un_banco(E, n, R, **kw) for _ in range(B)])
    tasa, sd = r[:, 0].mean(), r[:, 0].std()
    lo, hi = np.percentile(r[:, 0], [2.5, 97.5])
    return (f'{nombre:42s} n={n:3d} R={R:2d}  algún falso={tasa:6.3f}  sd entre bancos={sd:5.3f}  '
            f'rango95=[{lo:.3f}, {hi:.3f}]  por fact={r[:, 1].mean():.3f}  cobertura={r[:, 2].mean():.3f}')


def aa_real(x):
    """A/A y pendiente por ronda sobre las corridas reales de cada versión."""
    lineas = []
    for exp, ver in [('piloto-8-tareas', 'A'), ('a-vs-b-haiku', 'A'), ('a-vs-b-haiku', 'B')]:
        p = x[(x.experimento == exp) & (x.version == ver)].sort_values(['tarea', 'repeticion'])
        R = p.groupby('tarea').size().min()
        p = p.groupby('tarea').head(R)
        X = p[CONTINUAS].to_numpy().reshape(-1, R, len(CONTINUAS))
        n, mitad = X.shape[0], R // 2
        falso, _, cubre = informes(X, cortes_al_azar(5000, n, R, mitad), mitad)
        ft, pt, _ = informes(X, corte_temporal(n, R, mitad), mitad)
        lineas.append(f'{exp}, versión {ver}: {n} tareas × {R} corridas')
        lineas.append(f'  corte al azar (5000 cortes): algún falso={falso.mean():.3f}  cobertura={cubre.mean():.3f}')
        lineas.append(f'  corte temporal ({mitad} primeras contra {R - mitad} últimas): algún falso={bool(ft[0])}  '
                      f'rechazos sin corregir={dict(zip(CONTINUAS, pt[0].tolist()))}')
        dem = p[CONTINUAS] - p.groupby('tarea')[CONTINUAS].transform('mean')
        ronda = p.repeticion.to_numpy() - p.repeticion.mean()
        pend = {m: stats.linregress(ronda, dem[m]) for m in CONTINUAS}
        lineas.append('  pendiente por ronda, en log (p): '
                      + ', '.join(f'{m} {r.slope:+.3f} ({r.pvalue:.3f})' for m, r in pend.items()))
    return lineas


def main():
    x = corridas_log()
    res = residuos(x)
    E = res.to_numpy()
    out = [f'Corridas: {len(x)}. Éxito medio: {x.exito.mean():.3f}. Residuos: {len(res)}.', '',
           'Desvío de los residuos (log):', res.std().round(3).to_string(), '',
           'Correlación entre métricas:', res.corr().round(2).to_string(), '']

    out.append('--- 1. Precisión, sin deriva (2000 bancos, 200 cortes al azar cada uno) ---')
    out.append(resumen(E, 'plan del avance (15 × 10)', 15, 10))
    out.append(resumen(E, '11 tareas × 10', 11, 10))
    out.append(resumen(E, '15 × 20', 15, 20))
    out.append(resumen(E, '30 × 10', 30, 10))
    r4 = np.array([un_banco(E, 15, 10)[0] for _ in range(4 * 2000)]).reshape(2000, 4).mean(1)
    out.append(f'{"4 versiones con A/A propia (4 × 15 × 10)":42s}           algún falso={r4.mean():6.3f}  '
               f'sd entre bancos={r4.std():5.3f}')
    out.append('')

    out.append('--- 2. Deriva común en el tiempo (1000 bancos) ---')
    for dv in [0.1, 0.2, 0.4]:
        out.append(resumen(E, f'deriva {dv}, cortes al azar', 15, 10, B=1000, deriva=dv))
        out.append(resumen(E, f'deriva {dv}, corte temporal', 15, 10, B=1000, deriva=dv, temporal=True))
    out.append('')

    out.append('--- 3. Fuera de los supuestos (600 bancos, 1000 cortes al azar cada uno) ---')
    for nombre, kw in [('base', {}), ('tareas con ruido muy distinto (sd 0,7)', dict(escala_sd=0.7)),
                       ('colas pesadas (t de 3 grados)', dict(colas=3)),
                       ('las dos cosas', dict(escala_sd=0.7, colas=3))]:
        r = np.array([un_banco(E, 15, 10, S=1000, **kw)[0] for _ in range(600)])
        mc = np.sqrt(r.mean() * (1 - r.mean()) / 1000)
        out.append(f'{nombre:42s} algún falso={r.mean():.3f}  sd entre bancos={r.std():.4f}  '
                   f'sd de simulación={mc:.4f}')
    out.append('')

    out.append('--- 4. A/A sobre las corridas reales (datos de desarrollo) ---')
    out.extend(aa_real(x))

    texto = '\n'.join(out) + '\n'
    print(texto)
    (SALIDA / 'aa_banco.txt').write_text(texto, encoding='utf-8')


if __name__ == '__main__':
    sys.exit(main())
