"""El adaptador de Claude Code contra su propia telemetría, en todas las corridas reales del banco.

Cada fila de `claude_code.cargar` sale del resumen de la sesión (el resultado final del stream). La
telemetría trae además una línea por llamada al modelo. Son dos registros independientes del mismo
trabajo, así que la fila tiene que coincidir con la suma de sus llamadas. Es la evidencia de que el
formato común (R1) carga bien lo que registra el agente.
"""
import json
from pathlib import Path

import pytest

import claude_code
from formato import COLUMNAS

BANCO = Path(__file__).parents[2] / 'banco' / 'corridas'
EXPERIMENTOS = ['piloto-8-tareas', 'a-vs-b-haiku', 'calibracion-t09-t11', 'calibracion-t09-t11-b']
CORRIDAS = {'piloto-8-tareas': 48, 'a-vs-b-haiku': 80, 'calibracion-t09-t11': 15, 'calibracion-t09-t11-b': 15}


@pytest.fixture(scope='module', params=EXPERIMENTOS)
def experimento(request):
    corridas, llamadas, herramientas = claude_code.cargar(BANCO / request.param)
    suma = llamadas.groupby('corrida').agg(
        costo=('costo_usd', 'sum'), salida=('tokens_salida', 'sum'), entrada=('tokens_entrada', 'sum'),
        lectura=('tokens_cache_lectura', 'sum'), escritura=('tokens_cache_escritura', 'sum'),
        llamadas=('modelo', 'size'))
    return request.param, corridas.set_index('corrida').join(suma, how='left'), herramientas


def test_todas_las_corridas_completas(experimento):
    nombre, x, _ = experimento
    assert len(x) == CORRIDAS[nombre]
    assert not x[[c for c in COLUMNAS if c != 'repeticion']].isna().any().any()


def test_el_costo_es_la_suma_de_las_llamadas(experimento):
    _, x, _ = experimento
    assert x.costo_usd.to_numpy() == pytest.approx(x.costo.to_numpy(), rel=1e-9)


def test_los_tokens_son_la_suma_de_las_llamadas(experimento):
    _, x, _ = experimento
    assert (x.tokens_salida == x.salida).all()
    # La entrada incluye los tokens leídos y escritos en caché.
    assert (x.tokens_entrada == x.entrada + x.lectura + x.escritura).all()


def test_un_paso_es_una_llamada_al_modelo(experimento):
    _, x, _ = experimento
    assert (x.pasos == x.llamadas).all()


def test_los_usos_de_herramientas_coinciden(experimento):
    _, x, herramientas = experimento
    assert (x.usos_de_herramientas == herramientas.groupby('corrida').size().reindex(x.index, fill_value=0)).all()


def test_jsonl_con_separadores_de_linea_dentro_de_un_texto(tmp_path):
    """Pasó con T13-C-01 del experimento final: la telemetría traía U+2028 y U+2029 dentro de un texto."""
    eventos = [{'texto': 'uno\u2028dos\u2029tres\x85cuatro'}, {'texto': 'otro'}]
    archivo = tmp_path / 'otel.jsonl'
    archivo.write_text(''.join(json.dumps(e, ensure_ascii=False) + '\n' for e in eventos), encoding='utf-8')
    assert claude_code._jsonl(archivo) == eventos
