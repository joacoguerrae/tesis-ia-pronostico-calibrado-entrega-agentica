"""Busca corridas que no sirven por un problema de infraestructura. No muestra éxitos, costos ni duraciones,
así se puede usar con el experimento en marcha sin ver los resultados.

Es de infraestructura una corrida sin ninguna llamada al modelo, o que terminó con un error que no es un tope. Las
que se cortaron por un tope (tiempo, turnos o presupuesto) valen y se listan aparte.

Uso: python revisar.py corridas/final
"""
import json
import sys
from pathlib import Path

TOPES = ('error_max_turns', 'error_max_budget_usd')


def leer_lineas(ruta):
    if not ruta.exists():
        return []
    lineas = []
    for l in ruta.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            lineas.append(json.loads(l))
        except ValueError:
            pass  # una línea cortada cuando se mató el proceso
    return lineas


def revisar(d):
    """('ok' | 'tope' | 'infraestructura', motivo) de una corrida terminada."""
    meta = json.loads((d / 'corrida.json').read_text(encoding='utf-8'))
    otel = leer_lineas(d / 'otel.jsonl')
    if not any(str(e.get('event.name') or e.get('_cuerpo') or '').endswith('api_request') for e in otel):
        return 'infraestructura', 'sin llamadas al modelo en la telemetría'
    if meta['termino'] == 'tiempo agotado':
        return 'tope', 'tiempo'
    fin = next((e for e in reversed(leer_lineas(d / 'stream.jsonl')) if e.get('type') == 'result'), None)
    if fin is None:
        return 'infraestructura', 'Claude Code terminó sin resultado'
    if fin.get('subtype') in TOPES:
        return 'tope', fin['subtype']
    if fin.get('is_error') or fin.get('subtype') != 'success':
        return 'infraestructura', str(fin.get('result') or fin.get('subtype'))[:200]
    return 'ok', ''


if __name__ == '__main__':
    carpeta = Path(sys.argv[1])
    plan = json.loads((carpeta / 'plan.json').read_text(encoding='utf-8'))['plan']
    hechas = [c['id'] for c in plan if (carpeta / c['id'] / 'corrida.json').exists()]
    estados = {i: revisar(carpeta / i) for i in hechas}
    print(f'{len(hechas)} de {len(plan)} corridas terminadas.')
    for tipo, titulo in (('infraestructura', 'Para repetir'), ('tope', 'Cortadas por un tope (valen)')):
        malas = {i: m for i, (t, m) in estados.items() if t == tipo}
        print(f'{titulo}: {len(malas)}')
        for i, motivo in malas.items():
            print(f'  {i}: {motivo}')
