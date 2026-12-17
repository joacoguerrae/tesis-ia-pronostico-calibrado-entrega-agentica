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


# --- Control del modelo de los subagentes -------------------------------------------------------------
# Se parte de una corrida real del piloto (todo en claude-sonnet-5-5) y se le cambian las filas a mano.

import json
import shutil
import warnings


def _copia(tmp_path, cambiar):
    """Copia registro-r1 y le aplica `cambiar(evento)` a cada línea de la telemetría."""
    destino = tmp_path / 'registro-r1'
    shutil.copytree(DATOS / 'registro-r1', destino)
    tel = destino / 'telemetry.jsonl'
    eventos = [json.loads(l) for l in tel.read_text().splitlines() if l.strip()]
    tel.write_text('\n'.join(json.dumps(cambiar(e)) for e in eventos) + '\n')
    return destino


def _primer_agente(nuevo):
    visto = {'listo': False}

    def cambiar(e):
        if e['kind'] == 'effort' and e.get('scope') == 'agent' and not visto['listo']:
            visto['listo'] = True
            if nuevo is None:
                e.pop('models')
            else:
                e['models'] = nuevo
        return e
    return cambiar


def test_el_piloto_usa_solo_el_modelo_declarado(piloto):
    assert piloto.modelo_ok.all()
    assert (piloto.subagentes_otro_modelo == 0).all()
    assert piloto.modelos_vistos.unique().tolist() == ['claude-sonnet-5-5']


def test_un_subagente_en_otro_modelo_marca_la_corrida(tmp_path):
    fila = rootshift.corrida(_copia(tmp_path, _primer_agente(['claude-haiku-5-5'])))
    assert not fila['modelo_ok']
    assert fila['subagentes_otro_modelo'] == 1
    assert fila['subagentes_otro_modelo_detalle'] == 'builder=claude-haiku-5-5'
    assert not fila['sesion_otro_modelo']
    assert fila['modelos_vistos'] == 'claude-haiku-5-5,claude-sonnet-5-5'


def test_version_haiku_con_subagentes_en_sonnet(tmp_path):
    # El caso que importa para el brazo B: se declara Haiku pero los subagentes siguen en Sonnet.
    def a_haiku(e):
        if e['kind'] == 'run-start':
            e['claude_code_model'] = 'claude-haiku-5-5'
        return e
    fila = rootshift.corrida(_copia(tmp_path, a_haiku))
    assert fila['version'].startswith('claude-haiku-5-5/')
    assert not fila['modelo_ok']
    assert fila['sesion_otro_modelo']
    assert fila['subagentes_otro_modelo'] == fila['subagentes']


def test_sufijo_de_fecha_cuenta_como_el_mismo_modelo(tmp_path):
    fila = rootshift.corrida(_copia(tmp_path, _primer_agente(['claude-sonnet-5-5-20261001'])))
    assert fila['modelo_ok']


def test_sin_models_no_se_da_por_bueno(tmp_path):
    fila = rootshift.corrida(_copia(tmp_path, _primer_agente(None)))
    assert not fila['modelo_ok']
    assert fila['subagentes_otro_modelo_detalle'] == 'builder=sin-models'


def test_cargar_avisa_y_no_descarta(tmp_path):
    _copia(tmp_path, _primer_agente(['claude-haiku-5-5']))
    with pytest.warns(UserWarning, match='registro-r1'):
        df = rootshift.cargar(tmp_path)
    assert len(df) == 1 and not df.modelo_ok.iloc[0]


def test_cargar_no_avisa_si_todo_coincide():
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        rootshift.cargar(DATOS, EVAL_A_STORY)
