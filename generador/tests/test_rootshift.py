"""El adaptador de Rootshift sobre las 6 corridas del piloto del 2026-11-30 (tests/datos/rootshift-piloto).

Los valores esperados se sacaron a mano del ledger y del stream de Claude Code de cada corrida.
"""
from pathlib import Path

import pytest

import rootshift
from formato import COLUMNAS

DATOS = Path(__file__).parent / 'datos' / 'rootshift-piloto'
EVAL_A_STORY = {'06-ev-filtrar-salas': '03-us-filtrar-salas', '06-ev-registro': '03-us-registro'}


@pytest.fixture(scope='module')
def piloto():
    return rootshift.cargar(DATOS, EVAL_A_STORY).set_index('corrida')


def test_una_fila_por_corrida_con_las_columnas_del_formato(piloto):
    assert len(piloto) == 6
    assert set(COLUMNAS) <= set(piloto.reset_index().columns)
    assert piloto.version.unique().tolist() == ['claude-sonnet-5-5/medium/239201ec']
    assert sorted(piloto.groupby('tarea').repeticion.apply(list).tolist()) == [[1, 2, 3], [1, 2, 3]]


def test_la_sesion_ya_incluye_a_los_subagentes(piloto):
    # Los tokens de la sesión coinciden con el modelUsage de Claude Code; sumarle los subagentes duplica.
    r1 = piloto.loc['registro-r1']
    assert r1.tokens_salida == 39726
    assert r1.tokens_entrada == 174 + 2361098 + 214836
    assert r1.pasos == 77 and r1.mensajes_subagentes == 43


def test_costo_del_stream_y_duracion_del_outcome(piloto):
    r1 = piloto.loc['registro-r1']
    assert r1.costo_usd == pytest.approx(1.2804698)
    assert r1.duracion_s == pytest.approx(237.309)


def test_exito_con_la_ultima_eval(piloto):
    assert (piloto.exito == 1).all()
    assert piloto.groupby('tarea').escenarios.first().to_dict() == {'03-us-filtrar-salas': 7, '03-us-registro': 10}


def test_target_que_no_es_story_se_resuelve_por_la_eval(piloto):
    assert piloto.loc['filtrar-salas-r1'].tarea == '03-us-filtrar-salas'
    assert piloto.loc['filtrar-salas-r1'].tarea_por_eval
    assert piloto.tarea_por_eval.sum() == 1


def test_sin_diccionario_no_adivina_la_story():
    with pytest.raises(ValueError, match='eval_a_story'):
        rootshift.corrida(DATOS / 'filtrar-salas-r1')
