"""Generador de facts, versión 0.

Compara dos versiones sobre las mismas tareas. Para cada métrica calcula la
diferencia por tarea, la promedia entre tareas y la clasifica en uno de tres
estados:
- diferencia: el test pareado rechaza "no hay diferencia" después de corregir
  por Benjamini-Hochberg entre las métricas del informe;
- equivalencia: no hay diferencia y el IC 90 % cae entero dentro del margen
  (equivale a un TOST con alfa 0,05);
- no concluyente: ninguna de las dos.
En el éxito, si todas las corridas de las dos versiones dan lo mismo (todas resueltas o
ninguna), no hay variación con la que estimar la incertidumbre: el fact queda no
concluyente y el texto lo dice, en lugar de declarar una equivalencia con intervalo de 0 a 0.
Con menos de dos tareas tampoco hay con qué estimar la incertidumbre: todos los facts quedan no
concluyentes y el veredicto es "sin conclusión".
El texto de cada fact se arma con plantillas a partir de los valores calculados.

El veredicto tiene dos partes, según los roles de las métricas (sección 2.3):
- Eficiencia: combina los facts de costo, tokens, pasos y duración en uno de cinco
  resultados.
  - b domina / a domina: una versión mejora en al menos una métrica y en las demás
    no empeora más allá del margen (no inferioridad: el límite del IC 90 % del lado
    malo queda dentro del margen);
  - trade-off: hay métricas que mejoran y métricas que empeoran;
  - equivalentes: todas las métricas son equivalentes;
  - sin conclusión: cualquier otro caso.
- Guarda del éxito: el éxito no entra en la eficiencia y se informa aparte, con su
  margen de 5 puntos: mejora, empeora, equivalente, no empeora, no mejora, sin
  variación o incierto.
Así la duda sobre el éxito queda escrita, pero no esconde lo que se sabe de la
eficiencia. La elección entre las dos partes queda para quien decide.
Es una función determinista de los facts: no agrega ningún test.
"""
import numpy as np
import pandas as pd
from scipy import stats

from formato import MEJORA, METRICAS

ALFA = 0.05
# El test pareado necesita al menos dos tareas: con una, todo queda no concluyente.
MIN_TAREAS = 2
# 5 puntos de éxito; 10 % en las métricas en escala log.
MARGEN = {'proporcion': 0.05, 'log': np.log(1.10)}

# Nombre de cada métrica en el texto y si va en plural.
NOMBRES = {
    'exito': ('la tasa de éxito', False),
    'costo_usd': ('el costo', False),
    'tokens_entrada': ('los tokens de entrada', True),
    'tokens_salida': ('los tokens de salida', True),
    'pasos': ('los pasos', True),
    'duracion_s': ('la duración', False),
}


def diferencias_por_tarea(df, a, b):
    x = df[df.version.isin([a, b])].copy()
    for m, tipo in METRICAS.items():
        if tipo == 'log':
            x[m] = np.log(x[m].where(x[m] > 0))
    medias = x.groupby(['tarea', 'version'])[list(METRICAS)].mean().unstack('version')
    return pd.DataFrame({m: medias[m][b] - medias[m][a] for m in METRICAS})


def comparar(df, a, b, alfa=ALFA):
    d = diferencias_por_tarea(df, a, b)
    corridas = df[df.version.isin([a, b])]
    filas = []
    for m, tipo in METRICAS.items():
        valores = corridas[m].dropna().unique()
        x = d[m].dropna()
        n = len(x)
        if n < MIN_TAREAS:
            # Con una sola tarea no hay variación entre tareas con la que estimar la incertidumbre: sin
            # IC y sin test. Antes el desvío salía NaN, el p caía en 0 y se declaraba una diferencia.
            filas.append(dict(metrica=m, tipo=tipo, n_tareas=n, efecto=x.mean() if n else np.nan,
                              ic_inf=np.nan, ic_sup=np.nan, ic90_inf=np.nan, ic90_sup=np.nan, p=1.0,
                              valor_unico=valores[0] if tipo == 'proporcion' and len(valores) == 1 else np.nan))
            continue
        efecto, ee = x.mean(), x.std() / np.sqrt(n)
        t = stats.t(n - 1)
        filas.append(dict(
            metrica=m, tipo=tipo, n_tareas=n, efecto=efecto,
            ic_inf=efecto - t.ppf(1 - alfa / 2) * ee, ic_sup=efecto + t.ppf(1 - alfa / 2) * ee,
            ic90_inf=efecto - t.ppf(1 - alfa) * ee, ic90_sup=efecto + t.ppf(1 - alfa) * ee,
            # Si todas las tareas dan la misma diferencia (pasa con el éxito y pocas tareas), el IC colapsa.
            p=2 * t.sf(abs(efecto) / ee) if ee > 0 else float(efecto == 0),
            valor_unico=valores[0] if tipo == 'proporcion' and len(valores) == 1 else np.nan,
        ))
    facts = pd.DataFrame(filas)
    facts['q'] = stats.false_discovery_control(facts.p)
    margen = facts.tipo.map(MARGEN)
    equivalente = (facts.ic90_inf > -margen) & (facts.ic90_sup < margen)
    facts['estado'] = np.select([facts.q < alfa, equivalente], ['diferencia', 'equivalencia'], 'no concluyente')
    facts.loc[facts.valor_unico.notna(), 'estado'] = 'no concluyente'
    facts['texto'] = [redactar(f, a, b) for f in facts.itertuples()]
    return facts


def _valor(f, v, signo=True):
    v = (np.exp(v) - 1) * 100 if f.tipo == 'log' else v * 100
    texto = f'{v:+.0f}' if f.tipo == 'log' else f'{v:+.1f}'.replace('.', ',')
    return texto if signo else texto.lstrip('+-')


def redactar(f, a, b):
    nombre, plural = NOMBRES[f.metrica]
    n = 'n' if plural else ''
    unidad = ' %' if f.tipo == 'log' else ' puntos'
    if not np.isnan(f.valor_unico):
        cuantas = 'todas las corridas de las dos versiones resolvieron' if f.valor_unico else \
            'ninguna corrida de las dos versiones resolvió'
        return f'No se puede comparar {nombre} de {a} a {b}: {cuantas} su tarea ({f.n_tareas} tareas).'
    if f.n_tareas < MIN_TAREAS:
        return (f'No se puede concluir si {nombre} cambia{n} de {a} a {b}: con {f.n_tareas} tarea no se puede '
                f'estimar la incertidumbre (hacen falta al menos {MIN_TAREAS}).')
    if f.estado == 'diferencia':
        verbo = 'sube' if f.efecto > 0 else 'baja'
        return (f'De {a} a {b}, {nombre} {verbo}{n} {_valor(f, f.efecto, signo=False)}{unidad} '
                f'(IC 95 %: de {_valor(f, f.ic_inf)} a {_valor(f, f.ic_sup)}{unidad}; {f.n_tareas} tareas).')
    if f.estado == 'equivalencia':
        margen = '10 %' if f.tipo == 'log' else '5 puntos'
        verbo = 'son equivalentes' if plural else 'es equivalente'
        return (f'{nombre[0].upper() + nombre[1:]} {verbo} entre {a} y {b}: la diferencia queda dentro de '
                f'±{margen} (IC 90 %: de {_valor(f, f.ic90_inf)} a {_valor(f, f.ic90_sup)}{unidad}; '
                f'{f.n_tareas} tareas).')
    return (f'No se puede concluir si {nombre} cambia{n} de {a} a {b} '
            f'(IC 95 %: de {_valor(f, f.ic_inf)} a {_valor(f, f.ic_sup)}{unidad}; {f.n_tareas} tareas).')


VEREDICTOS = ['b domina', 'a domina', 'trade-off', 'equivalentes', 'sin conclusión']
GUARDAS = ['mejora', 'empeora', 'equivalente', 'no empeora', 'no mejora', 'sin variación', 'incierto']
EFICIENCIA = [m for m, tipo in METRICAS.items() if tipo == 'log']


def casos(facts):
    """Qué dice cada fact de B frente a A, como columnas booleanas por métrica.

    mejor / peor: hay diferencia, en la dirección buena o en la mala.
    no_peor / no_mejor: sin diferencia, el IC 90 % no llega al margen del lado malo o del bueno.
    igual: equivalencia.
    """
    f = facts.set_index('metrica')
    s = f.index.map(MEJORA).to_numpy()
    margen = f.tipo.map(MARGEN).to_numpy()
    dif = (f.estado == 'diferencia').to_numpy()
    bueno = s * f.efecto.to_numpy()
    lim_malo = np.maximum(-s * f.ic90_inf, -s * f.ic90_sup).to_numpy()
    lim_bueno = np.maximum(s * f.ic90_inf, s * f.ic90_sup).to_numpy()
    return pd.DataFrame(dict(
        mejor=dif & (bueno > 0),
        peor=dif & (bueno < 0),
        no_peor=~dif & (lim_malo < margen),
        no_mejor=~dif & (lim_bueno < margen),
        igual=(f.estado == 'equivalencia').to_numpy(),
    ), index=f.index)


def combinar(c):
    """Veredicto a partir de los casos, y lo que afirma sobre cada métrica.

    Devuelve el veredicto y un dict métrica -> afirmación ('mejor', 'peor', 'no peor',
    'no mejor', 'igual' o None). Un veredicto es falso si alguna de sus afirmaciones lo es.
    """
    afirma = dict.fromkeys(c.index)
    if c.mejor.any() and c.peor.any():
        for m in c.index[c.mejor]:
            afirma[m] = 'mejor'
        for m in c.index[c.peor]:
            afirma[m] = 'peor'
        return 'trade-off', afirma
    if c.mejor.any() and (c.mejor | c.no_peor).all():
        return 'b domina', {m: 'mejor' if c.mejor[m] else 'no peor' for m in c.index}
    if c.peor.any() and (c.peor | c.no_mejor).all():
        return 'a domina', {m: 'peor' if c.peor[m] else 'no mejor' for m in c.index}
    if not c.mejor.any() and not c.peor.any() and c.igual.all():
        return 'equivalentes', dict.fromkeys(c.index, 'igual')
    return 'sin conclusión', afirma


def guarda_exito(facts):
    """Estado de la guarda del éxito y su texto, a partir del fact del éxito."""
    f = next(facts[facts.metrica == 'exito'].itertuples())
    margen = MARGEN['proporcion']
    ic90 = f'IC 90 %: de {_valor(f, f.ic90_inf)} a {_valor(f, f.ic90_sup)} puntos'
    if not np.isnan(f.valor_unico):
        cuantas = 'todas las corridas de las dos versiones resolvieron' if f.valor_unico else \
            'ninguna corrida de las dos versiones resolvió'
        return 'sin variación', f'sin variación: {cuantas} su tarea'
    if f.n_tareas < MIN_TAREAS:
        return 'incierto', (f'con {f.n_tareas} tarea no se puede estimar la incertidumbre '
                            f'(hacen falta al menos {MIN_TAREAS})')
    if f.estado == 'diferencia':
        estado = 'mejora' if f.efecto > 0 else 'empeora'
        return estado, (f'la tasa de éxito {"sube" if f.efecto > 0 else "baja"} {_valor(f, f.efecto, signo=False)} '
                        f'puntos (IC 95 %: de {_valor(f, f.ic_inf)} a {_valor(f, f.ic_sup)} puntos)')
    if f.estado == 'equivalencia':
        return 'equivalente', f'la tasa de éxito es equivalente, dentro de ±5 puntos ({ic90})'
    if f.ic90_inf > -margen:
        return 'no empeora', f'la tasa de éxito no baja más de 5 puntos, pero podría subir más ({ic90})'
    if f.ic90_sup < margen:
        return 'no mejora', f'la tasa de éxito no sube más de 5 puntos, pero podría bajar más ({ic90})'
    return 'incierto', f'no se puede descartar un cambio de más de 5 puntos en la tasa de éxito ({ic90})'


def _lista(metricas):
    nombres = [NOMBRES[m][0] for m in metricas]
    return nombres[0] if len(nombres) == 1 else ', '.join(nombres[:-1]) + ' y ' + nombres[-1]


def veredicto(facts, a, b):
    """Veredicto de eficiencia y guarda del éxito, a partir de los facts de comparar()."""
    eficiencia = facts[facts.metrica.isin(EFICIENCIA)]
    c = casos(eficiencia)
    v, afirma = combinar(c)
    n = int(eficiencia.n_tareas.max())  # puede haber tareas con éxito medido y sin eficiencia
    mejoran, empeoran = list(c.index[c.mejor]), list(c.index[c.peor])
    if v == 'b domina':
        texto = (f'{b} domina a {a} en eficiencia: mejora en {_lista(mejoran)} y no empeora más allá '
                 f'del margen en el resto')
    elif v == 'a domina':
        texto = (f'{a} domina a {b} en eficiencia: {b} empeora en {_lista(empeoran)} y no mejora más allá '
                 f'del margen en el resto')
    elif v == 'trade-off':
        texto = (f'Trade-off de eficiencia entre {a} y {b}: {b} mejora en {_lista(mejoran)}, '
                 f'pero empeora en {_lista(empeoran)}')
    elif v == 'equivalentes':
        texto = f'{a} y {b} son equivalentes en eficiencia'
    elif n < MIN_TAREAS:
        texto = (f'Sin conclusión de eficiencia entre {a} y {b}: hacen falta al menos {MIN_TAREAS} tareas para '
                 f'estimar la incertidumbre')
    else:
        if mejoran:
            bloquean, que = c.index[~(c.mejor | c.no_peor)], 'un empeoramiento'
            texto = f'Sin conclusión de eficiencia entre {a} y {b}: {b} mejora en {_lista(mejoran)}, pero '
        elif empeoran:
            bloquean, que = c.index[~(c.peor | c.no_mejor)], 'una mejora'
            texto = f'Sin conclusión de eficiencia entre {a} y {b}: {b} empeora en {_lista(empeoran)}, pero '
        else:
            bloquean, que = c.index[~c.igual], 'un cambio'
            texto = f'Sin conclusión de eficiencia entre {a} y {b}: '
        texto += f'no se puede descartar {que} mayor que el margen en {_lista(bloquean)}'
    guarda, texto_guarda = guarda_exito(facts)
    return dict(veredicto=v, texto=f'{texto} ({n} tareas).', afirma=afirma,
                mejoran=mejoran, empeoran=empeoran,
                guarda=guarda, texto_guarda=f'Guarda del éxito, de {a} a {b}: {texto_guarda}.')
