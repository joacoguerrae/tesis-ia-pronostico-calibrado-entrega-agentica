"""Busca corridas que no sirven por un problema de infraestructura. No muestra éxitos, costos ni duraciones,
así se puede usar con el experimento en marcha sin ver los resultados.

Es de infraestructura una corrida sin ninguna llamada al modelo, o que terminó con un error que no es un tope. Las
que se cortaron por un tope (tiempo, turnos o presupuesto) valen y se listan aparte.

También lista las corridas en las que el agente menciona la carpeta de las tareas, donde están los tests. El control
del corredor (`toco_banco`) no reconoce en Windows las rutas con barra invertida; este admite las dos barras. Una
corrida listada hay que mirarla a mano: mencionar la carpeta no prueba que el agente haya leído los tests.

Uso: python revisar.py corridas/final
"""
import json
import re
import sys
from pathlib import Path

TOPES = ('error_max_turns', 'error_max_budget_usd')
TAREAS = re.compile(r'banco/tareas|/tareas/T\d\d', re.IGNORECASE)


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


def menciona_tareas(d):
    """Si en la salida o en la telemetría de la corrida aparece la carpeta de las tareas del banco."""
    for archivo in ('stream.jsonl', 'otel.jsonl'):
        if (d / archivo).exists():
            texto = (d / archivo).read_text(encoding='utf-8', errors='replace')
            # En el JSON, cada barra invertida viene escapada una o más veces.
            if TAREAS.search(re.sub(r'\\+', '/', texto)):
                return True
    return False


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
    tocaron = [i for i in hechas if menciona_tareas(carpeta / i)]
    print(f'Mencionan la carpeta de las tareas (para mirar a mano): {len(tocaron)}')
    for i in tocaron:
        print(f'  {i}')
