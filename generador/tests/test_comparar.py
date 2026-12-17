"""comparar.py sobre brazos armados con copias de las corridas del piloto (tests/datos/rootshift-piloto).

Cada copia recibe un run-start.json con su brazo y su base. Para probar los controles se edita a mano lo
que haga falta (el pin, la hora de inicio, el modelo de un subagente).
"""
import json
import math
import shutil
from pathlib import Path

import pytest

import comparar

DATOS = Path(__file__).parent / 'datos' / 'rootshift-piloto'
EVAL_A_STORY = {'06-ev-filtrar-salas': '03-us-filtrar-salas', '06-ev-registro': '03-us-registro'}
STORIES = ['registro', 'filtrar-salas']


def _editar_jsonl(archivo, cambiar):
    eventos = [json.loads(l) for l in archivo.read_text().splitlines() if l.strip()]
    archivo.write_text('\n'.join(json.dumps(cambiar(e)) for e in eventos) + '\n')


def _copia(carpeta, origen, nombre, run_start):
    destino = carpeta / nombre
    shutil.copytree(DATOS / origen, destino)
    if run_start is not None:
        (destino / 'run-start.json').write_text(json.dumps(run_start))
    return destino


def _experimento(carpeta, brazos, campo='arm'):
    """brazos: dict brazo -> reps del piloto que usa (1 a 3), para las dos stories."""
    for brazo, reps in brazos.items():
        for s in STORIES:
            for r in reps:
                _copia(carpeta, f'{s}-r{r}', f'{s}-r{r}-{brazo}', {campo: brazo, 'base': f'base-{s}'})
    return carpeta


def _leer(carpeta, **kw):
    return comparar.leer_corridas(carpeta, eval_a_story=EVAL_A_STORY, **kw)


def _control(res, inicio):
    return next(c for c in res['controles'] if c['control'].startswith(inicio))


@pytest.fixture
def aa(tmp_path):
    """A y A' con las mismas tres corridas de cada story: la diferencia es exactamente cero."""
    return _experimento(tmp_path, {'A': [1, 2, 3], "A'": [1, 2, 3]})


@pytest.fixture
def ab(tmp_path):
    """A con las reps 1 y 2, B con las reps 2 y 3: brazos distintos sin efecto plantado."""
    return _experimento(tmp_path, {'A': [1, 2], 'B': [2, 3]})


def test_aa_identico_da_equivalentes_y_pasa_los_controles(aa):
    res = comparar.comparar(_leer(aa), 'A', "A'")
    assert not res['bloqueos']
    assert res['veredicto']['veredicto'] == 'equivalentes'
    assert res['veredicto']['guarda'] == 'sin variación'
    assert all(c['ok'] for c in res['controles'])
    assert res['versiones'] == {'A': ['claude-sonnet-5-5/medium/239201ec'],
                                "A'": ['claude-sonnet-5-5/medium/239201ec']}
    assert all(f['n_tareas'] == 2 for f in res['facts'])


def test_compara_por_brazo_aunque_la_version_sea_la_misma(aa):
    res = comparar.comparar(_leer(aa), 'A', "A'")
    corridas = [c for c in res['corridas'] if c['estado'] == 'entra']
    assert len(corridas) == 12
    assert sorted({(c['brazo'], c['repeticion']) for c in corridas}) == [
        (b, r) for b in ['A', "A'"] for r in (1, 2, 3)]


def test_invertir_los_brazos_invierte_los_efectos(ab):
    corridas = _leer(ab)
    ida = {f['metrica']: f for f in comparar.comparar(corridas, 'A', 'B')['facts']}
    vuelta = {f['metrica']: f for f in comparar.comparar(corridas, 'B', 'A')['facts']}
    for m, f in ida.items():
        assert f['efecto'] == pytest.approx(-vuelta[m]['efecto'])
        assert f['estado'] == vuelta[m]['estado']


def test_el_markdown_y_el_json_dicen_lo_mismo(ab):
    res = comparar.comparar(_leer(ab), 'A', 'B')
    md = comparar.a_markdown(res)
    js = json.loads(comparar.a_json(res), parse_constant=lambda c: pytest.fail(f'{c} en el JSON'))
    assert js['veredicto']['texto'] in md and js['veredicto']['texto_guarda'] in md
    for f in js['facts']:
        assert f['texto'] in md
        assert set(f['run_ids']) == {'A', 'B'} and len(f['run_ids']['A']) == 4
    assert js['parametros']['margen_eficiencia_pct'] == 10


def test_el_cambio_esta_en_porcentaje_y_en_puntos(ab):
    res = comparar.comparar(_leer(ab), 'A', 'B')
    costo = next(f for f in res['facts'] if f['metrica'] == 'costo_usd')
    assert costo['unidad'] == '%'
    assert costo['cambio'] == pytest.approx((math.exp(costo['efecto']) - 1) * 100)
    exito = next(f for f in res['facts'] if f['metrica'] == 'exito')
    assert exito['unidad'] == 'puntos'
    # Todas las corridas resolvieron: no hay intervalo que mostrar, ni un 0 a 0 que lo parezca.
    assert exito['sin_variacion'] and exito['cambio'] is None and exito['cambio_ic_inf'] is None
    assert '| la tasa de éxito | sin variación | – | – |' in comparar.a_markdown(res)


# --- Brazo ---------------------------------------------------------------------------------------------

def test_el_campo_del_brazo_es_configurable(tmp_path):
    _experimento(tmp_path, {'A': [1, 2], 'B': [2, 3]}, campo='brazo')
    bloqueado = comparar.comparar(_leer(tmp_path), 'A', 'B')
    assert any("el run-start no trae el campo 'arm'" in b for b in bloqueado['bloqueos'])
    res = comparar.comparar(_leer(tmp_path, campo_brazo='brazo'), 'A', 'B')
    assert not res['bloqueos']


def test_el_brazo_puede_venir_de_la_telemetria(tmp_path):
    for brazo, r in [('A', 1), ('B', 2)]:
        d = _copia(tmp_path, f'registro-r{r}', f'registro-{brazo}', None)
        _editar_jsonl(d / 'telemetry.jsonl', lambda e: {**e, 'arm': brazo} if e['kind'] == 'run-start' else e)
    corridas = _leer(tmp_path)
    assert sorted(corridas.brazo) == ['A', 'B']


def test_los_otros_brazos_no_entran_y_se_nombran(tmp_path):
    _experimento(tmp_path, {'A': [1, 2], "A'": [1, 2], 'B': [3]})
    res = comparar.comparar(_leer(tmp_path), 'A', "A'")
    assert {c['brazo'] for c in res['corridas']} == {'A', "A'"}
    assert res['otros_brazos'] == ['B']


# --- Qué entra y qué frena -----------------------------------------------------------------------------

def test_modelo_distinto_frena_y_excluir_lo_destraba(ab):
    malo = ab / 'registro-r2-B'
    _editar_jsonl(malo / 'telemetry.jsonl',
                  lambda e: {**e, 'models': ['claude-haiku-5-5']} if e.get('scope') == 'agent' else e)
    res = comparar.comparar(_leer(ab), 'A', 'B')
    assert res['veredicto'] is None and not res['facts']
    assert any(b.startswith('registro-r2-B: modelo distinto') for b in res['bloqueos'])
    assert 'No se comparó' in comparar.a_markdown(res)

    res = comparar.comparar(_leer(ab, excluir={'registro-r2-B': 'subagentes en Haiku'}), 'A', 'B')
    assert not res['bloqueos']
    fila = next(c for c in res['corridas'] if c['corrida'] == 'registro-r2-B')
    assert fila['estado'] == 'excluida' and fila['motivo'] == 'subagentes en Haiku'
    assert 'subagentes en Haiku' in comparar.a_markdown(res)


def test_no_corrio_queda_afuera_sin_frenar(ab):
    d = ab / 'registro-r9-B'
    d.mkdir()
    (d / 'run-start.json').write_text(json.dumps({'arm': 'B'}))
    res = comparar.comparar(_leer(ab), 'A', 'B')
    assert not res['bloqueos']
    fila = next(c for c in res['corridas'] if c['corrida'] == 'registro-r9-B')
    assert fila['estado'] == 'no corrió'


def test_una_corrida_ilegible_frena(ab):
    d = ab / 'registro-r2-B'
    (d / 'outcomes.jsonl').write_text((d / 'outcomes.jsonl').read_text() * 2)
    res = comparar.comparar(_leer(ab), 'A', 'B')
    assert any(b.startswith('registro-r2-B: error') for b in res['bloqueos'])


def test_un_brazo_sin_corridas_frena(ab):
    res = comparar.comparar(_leer(ab), 'A', 'C')
    assert "el brazo 'C' no tiene corridas que entren" in res['bloqueos']


# --- Controles -----------------------------------------------------------------------------------------

def test_pin_distinto_en_una_story(ab):
    _editar_jsonl(ab / 'registro-r3-B' / 'eval-reports' / 'index.jsonl', lambda e: {**e, 'pin': 'otro'})
    c = _control(comparar.comparar(_leer(ab), 'A', 'B'), 'mismo pin')
    assert c['ok'] is False and c['detalle'].endswith('03-us-registro')


def test_base_sin_dato_y_base_distinta(ab):
    corridas = _leer(ab, campo_base='no-existe')
    assert _control(comparar.comparar(corridas, 'A', 'B'), 'misma base')['ok'] is None
    (ab / 'registro-r2-A' / 'run-start.json').write_text(json.dumps({'arm': 'A', 'base': 'otra'}))
    assert _control(comparar.comparar(_leer(ab), 'A', 'B'), 'misma base')['ok'] is False


def test_story_de_un_solo_brazo_queda_afuera(ab):
    for r in (2, 3):
        shutil.rmtree(ab / f'filtrar-salas-r{r}-B')
    res = comparar.comparar(_leer(ab), 'A', 'B')
    c = _control(res, 'cada story')
    assert c['ok'] is False and '03-us-filtrar-salas' in c['detalle']
    assert all(f['n_tareas'] == 1 for f in res['facts'])


def test_reps_disparejas(ab):
    shutil.rmtree(ab / 'registro-r3-B')
    c = _control(comparar.comparar(_leer(ab), 'A', 'B'), 'misma cantidad')
    assert c['ok'] is False and c['detalle'] == '03-us-registro (2 contra 1)'


def test_orden_no_intercalado(ab):
    # Todas las corridas de B en registro arrancan un día después de las de A.
    for r in (2, 3):
        _editar_jsonl(ab / f'registro-r{r}-B' / 'outcomes.jsonl',
                      lambda e: {**e, 'started': '2026-12-01T00:00:00.000Z', 'ts': '2026-12-01T00:05:00.000Z'})
    c = _control(comparar.comparar(_leer(ab), 'A', 'B'), 'orden intercalado')
    assert c['ok'] is False and c['detalle'].endswith('03-us-registro')


def test_corrida_sin_costo(ab):
    (ab / 'registro-r2-B' / 'claude-session.stream.jsonl').unlink()
    c = _control(comparar.comparar(_leer(ab), 'A', 'B'), 'todas las corridas tienen costo')
    assert c['ok'] is False and c['detalle'] == 'registro-r2-B'


# --- Línea de comandos ---------------------------------------------------------------------------------

def test_main_escribe_un_informe_por_comparacion(tmp_path):
    corridas = _experimento(tmp_path / 'corridas', {'A': [1, 2], "A'": [1, 2], 'B': [3]})
    salida = tmp_path / 'informes'
    args = [str(corridas), '--a', 'A', '--b', "A'", '--b', 'B', '--salida', str(salida)]
    args += sum((['--eval-a-story', f'{k}={v}'] for k, v in EVAL_A_STORY.items()), [])
    assert comparar.main(args) == 0
    assert sorted(p.name for p in salida.iterdir()) == [
        'informe_A_vs_A_.json', 'informe_A_vs_A_.md', 'informe_A_vs_B.json', 'informe_A_vs_B.md']


def test_main_devuelve_2_si_algo_frena(ab, tmp_path):
    shutil.rmtree(ab / 'registro-r2-B' / 'eval-reports')
    (ab / 'registro-r2-B' / 'telemetry.jsonl').write_text('')
    args = [str(ab), '--a', 'A', '--b', 'B', '--salida', str(tmp_path / 'informes')]
    args += sum((['--eval-a-story', f'{k}={v}'] for k, v in EVAL_A_STORY.items()), [])
    assert comparar.main(args) == 2
