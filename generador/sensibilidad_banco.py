"""Sensibilidad de los resultados del banco (sección 5.4.3 de la tesis).

Repite las comparaciones de A con las demás versiones de dos maneras:
- con el costo recalculado sin el descuento de caché: todos los tokens de entrada, los leídos y los escritos
  en caché incluidos, se cobran al precio de entrada común;
- con márgenes de equivalencia de la mitad y del doble.

PRECIOS está en dólares por millón de tokens. Los valores salen de las propias corridas: `costo_con_cache` tiene que
reproducir el costo que informó Claude Code en cada llamada. Si no lo hace, los precios cambiaron y el
script se corta, porque el costo sin descuento tampoco valdría.

    PYTHONUTF8=1 python sensibilidad_banco.py ../banco/corridas/final
"""
import argparse
from contextlib import contextmanager
from pathlib import Path

import numpy as np

import claude_code
import generador

SALIDA = Path(__file__).parent / 'resultados'
PRECIOS = {  # entrada, escritura en caché, lectura de caché, salida
    'claude-sonnet-5-5': (2, 2.5, 0.1, 10),
    'claude-haiku-5-5': (0.1, 0.125, 0.01, 0.5),
    'claude-haiku-4-5-20251001': (1, 1.25, 0.1, 5),
}
TOKENS = ['tokens_entrada', 'tokens_cache_escritura', 'tokens_cache_lectura', 'tokens_salida']
MARGENES = {'mitad': (0.025, 0.05), 'base': (0.05, 0.10), 'doble': (0.10, 0.20)}


def _costo(llamadas, con_descuento):
    faltan = set(llamadas.modelo) - set(PRECIOS)
    if faltan:
        raise ValueError(f'Sin precio para: {sorted(map(str, faltan))}')
    precios = np.array([PRECIOS[m] for m in llamadas.modelo], float)
    if not con_descuento:
        precios[:, 1] = precios[:, 2] = precios[:, 0]
    return (llamadas[TOKENS].fillna(0).to_numpy(float) * precios).sum(axis=1) / 1e6


def costo_con_cache(llamadas):
    """El costo de cada llamada con la tabla de precios. Tiene que dar lo que informa Claude Code."""
    return _costo(llamadas, True)


def costo_sin_cache(llamadas):
    """El costo de cada llamada si la caché no tuviera descuento ni recargo."""
    return _costo(llamadas, False)


def sin_descuento(corridas, llamadas):
    """Las mismas corridas, con el costo sin el descuento de caché."""
    if not np.allclose(costo_con_cache(llamadas), llamadas.costo_usd, rtol=1e-6, atol=1e-9):
        raise ValueError('La tabla de precios no reproduce el costo que informó Claude Code')
    por_corrida = llamadas.assign(costo=costo_sin_cache(llamadas)).groupby('corrida').costo.sum()
    res = corridas.copy()
    res['costo_usd'] = res.corrida.map(por_corrida)
    if res.costo_usd.isna().any():
        raise ValueError('Hay corridas sin llamadas al modelo')
    return res


@contextmanager
def margenes(puntos, relativo):
    """Cambia los márgenes del generador mientras dura el bloque."""
    antes = dict(generador.MARGEN)
    generador.MARGEN.update(proporcion=puntos, log=np.log(1 + relativo))
    try:
        yield
    finally:
        generador.MARGEN.update(antes)


def comparar(corridas, b, a='A'):
    """Facts por métrica, veredicto de eficiencia y guarda."""
    facts = generador.comparar(corridas, a, b)
    v = generador.veredicto(facts, a, b)
    return facts.set_index('metrica'), v['veredicto'], v['guarda']


def informe(corridas, llamadas, a='A'):
    otras = sorted(set(corridas.version) - {a})
    pct = lambda v: (np.exp(v) - 1) * 100
    l = [f'Sensibilidad de los resultados: {len(corridas)} corridas, {len(llamadas)} llamadas al modelo.', '',
         'Costo con y sin el descuento de caché (cambio de A a cada versión, IC 95 %)']
    sin = sin_descuento(corridas, llamadas)
    for b in otras:
        for nombre, df in (('con', corridas), ('sin', sin)):
            facts, v, _ = comparar(df, b, a)
            f = facts.loc['costo_usd']
            l.append(f'  {b} {nombre}: {pct(f.efecto):+7.1f} % ({pct(f.ic_inf):+.1f} a {pct(f.ic_sup):+.1f}), '
                     f'{f.estado}; eficiencia: {v}')
    l += ['', 'Márgenes de equivalencia']
    for nombre, (puntos, relativo) in MARGENES.items():
        l.append(f'  {nombre}: ±{puntos * 100:g} puntos en el éxito y ±{relativo * 100:g} % en las demás')
        with margenes(puntos, relativo):
            for b in otras:
                facts, v, guarda = comparar(corridas, b, a)
                estados = ', '.join(f'{m} {e}' for m, e in facts.estado.items())
                l.append(f'    {b}: {v}; guarda: {guarda} | {estados}')
    return '\n'.join(l) + '\n'


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('carpeta', type=Path)
    corridas, llamadas, _ = claude_code.cargar(p.parse_args().carpeta)
    texto = informe(corridas, llamadas)
    (SALIDA / 'sensibilidad_banco.txt').write_text(texto, encoding='utf-8', newline='\n')
    print(texto)
