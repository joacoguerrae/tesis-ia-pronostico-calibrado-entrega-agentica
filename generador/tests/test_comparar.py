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
    assert any("la corrida no trae el campo 'arm'" in b for b in bloqueado['bloqueos'])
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


# --- Banco Pulso ---------------------------------------------------------------------------------------
# Corridas reales del banco (../banco/corridas), versionadas en el repo. Las que hay que modificar se copian.

BANCO = Path(__file__).parents[2] / 'banco' / 'corridas'


@pytest.fixture(scope='module')
def haiku():
    """Sonnet 5.5 (A) contra Haiku 5.5 (B): 8 tareas, 5 reps, intercaladas."""
    return comparar.comparar(comparar.leer_corridas(BANCO / 'a-vs-b-haiku'), 'A', 'B')


def _banco(tmp_path, nombres, experimento='a-vs-b-haiku'):
    for n in nombres:
        shutil.copytree(BANCO / experimento / n, tmp_path / n)
    return tmp_path


def test_banco_sonnet_contra_haiku(haiku):
    assert not haiku['bloqueos']
    assert haiku['formato'] == ['banco']
    assert haiku['versiones'] == {'A': ['claude-sonnet-5-5/sin esfuerzo/basica'],
                                  'B': ['claude-haiku-5-5/sin esfuerzo/basica']}
    assert sum(c['estado'] == 'entra' for c in haiku['corridas']) == 80
    costo = next(f for f in haiku['facts'] if f['metrica'] == 'costo_usd')
    assert costo['estado'] == 'diferencia' and costo['cambio'] < 0
    assert all(f['n_tareas'] == 8 for f in haiku['facts'])
    assert haiku['veredicto']['veredicto'] == 'trade-off'


def test_banco_controles(haiku):
    assert _control(haiku, 'mismo pin')['ok'] is None
    assert _control(haiku, 'misma base')['detalle'].startswith('no aplica al banco')
    for nombre in ['orden intercalado', 'todas las corridas son del mismo experimento',
                   'ninguna corrida tocó el banco', 'mismo entorno', 'misma cantidad']:
        assert _control(haiku, nombre)['ok'] is True, nombre


def test_banco_tandas_aparte_no_estan_intercaladas():
    # La calibración de T09 a T11 corrió A y B en dos tandas: el control lo tiene que ver.
    corridas = comparar.leer_corridas([BANCO / 'calibracion-t09-t11', BANCO / 'calibracion-t09-t11-b'])
    res = comparar.comparar(corridas, 'A', 'B')
    assert not res['bloqueos']
    orden = _control(res, 'orden intercalado')
    assert orden['ok'] is False and all(t in orden['detalle'] for t in ['T09', 'T10', 'T11'])
    assert _control(res, 'todas las corridas son del mismo experimento')['ok'] is False


def test_banco_modelo_distinto_frena(tmp_path):
    d = _banco(tmp_path, ['T01-A-01', 'T01-B-01'])
    _editar_jsonl(d / 'T01-B-01' / 'otel.jsonl',
                  lambda e: {**e, 'model': 'claude-sonnet-5-5'} if 'model' in e else e)
    res = comparar.comparar(comparar.leer_corridas(d), 'A', 'B')
    assert any(b.startswith('T01-B-01: modelo distinto') and 'declarado claude-haiku-5-5' in b
               for b in res['bloqueos'])


def test_banco_sin_telemetria_no_se_da_por_bueno(tmp_path):
    d = _banco(tmp_path, ['T01-A-01', 'T01-B-01'])
    (d / 'T01-A-01' / 'otel.jsonl').write_text('')
    res = comparar.comparar(comparar.leer_corridas(d), 'A', 'B')
    assert any(b.startswith('T01-A-01: modelo distinto (vistos ninguno') for b in res['bloqueos'])


def test_banco_sin_evaluacion_no_corrio(tmp_path):
    d = _banco(tmp_path, ['T01-A-01', 'T01-A-02', 'T01-B-01', 'T01-B-02'])
    (d / 'T01-B-02' / 'evaluacion.json').unlink()
    res = comparar.comparar(comparar.leer_corridas(d), 'A', 'B')
    assert not res['bloqueos']
    fila = next(c for c in res['corridas'] if c['corrida'] == 'T01-B-02')
    assert fila['estado'] == 'no corrió' and fila['brazo'] == 'B'
    assert _control(res, 'misma cantidad')['ok'] is False


def test_mezclar_formatos_se_marca(tmp_path):
    _banco(tmp_path, ['T01-A-01', 'T01-B-01'])
    _copia(tmp_path, 'registro-r1', 'registro-A', {'arm': 'A'})
    _copia(tmp_path, 'registro-r2', 'registro-B', {'arm': 'B'})
    res = comparar.comparar(_leer(tmp_path), 'A', 'B')
    assert _control(res, 'un solo formato')['ok'] is False
    assert res['formato'] == ['banco', 'rootshift']


def test_excluir_un_nombre_que_no_existe_falla(tmp_path):
    d = _banco(tmp_path, ['T01-A-01', 'T01-B-01'])
    with pytest.raises(ValueError, match='T99'):
        comparar.leer_corridas(d, excluir={'T99-A-01': 'no existe'})


def test_nombres_repetidos_entre_carpetas_llevan_la_carpeta(tmp_path):
    for carpeta in ['uno', 'dos']:
        _banco(tmp_path / carpeta, ['T01-A-01'])
    corridas = comparar.leer_corridas([tmp_path / 'uno', tmp_path / 'dos'],
                                      excluir={'dos/T01-A-01': 'repetida'})
    assert sorted(corridas.corrida) == ['dos/T01-A-01', 'uno/T01-A-01']
    assert corridas.set_index('corrida').loc['dos/T01-A-01', 'estado'] == 'excluida'


def test_main_con_dos_carpetas_del_banco(tmp_path):
    args = [str(BANCO / 'calibracion-t09-t11'), str(BANCO / 'calibracion-t09-t11-b'),
            '--a', 'A', '--b', 'B', '--salida', str(tmp_path)]
    assert comparar.main(args) == 0
    md = (tmp_path / 'informe_A_vs_B.md').read_text(encoding='utf-8')
    assert 'claude-haiku-5-5/sin esfuerzo/basica' in md and '**NO**' in md


def test_banco_corrida_que_toco_el_banco(tmp_path):
    d = _banco(tmp_path, ['T01-A-01', 'T01-A-02', 'T01-B-01', 'T01-B-02'])
    meta = json.loads((d / 'T01-B-01' / 'corrida.json').read_text(encoding='utf-8'))
    (d / 'T01-B-01' / 'corrida.json').write_text(json.dumps({**meta, 'toco_banco': True}), encoding='utf-8')
    c = _control(comparar.comparar(comparar.leer_corridas(d), 'A', 'B'), 'ninguna corrida tocó el banco')
    assert c['ok'] is False and c['detalle'] == 'T01-B-01'


def test_sin_salida_no_escribe_en_la_carpeta_de_las_corridas(tmp_path, monkeypatch):
    monkeypatch.setattr(comparar, 'COMPARACIONES', tmp_path / 'comparaciones')
    corridas = _banco(tmp_path / 'mi-experimento', ['T01-A-01', 'T01-B-01'])
    antes = sorted(p.name for p in corridas.iterdir())
    assert comparar.main([str(corridas), '--a', 'A', '--b', 'B']) == 0
    assert sorted(p.name for p in corridas.iterdir()) == antes
    assert sorted(p.name for p in (tmp_path / 'comparaciones' / 'mi-experimento').iterdir()) == [
        'informe_A_vs_B.json', 'informe_A_vs_B.md']


def test_sin_salida_con_dos_carpetas_las_une(tmp_path, monkeypatch):
    monkeypatch.setattr(comparar, 'COMPARACIONES', tmp_path)
    assert comparar.salida_por_defecto([BANCO / 'calibracion-t09-t11', BANCO / 'calibracion-t09-t11-b']) == \
        tmp_path / 'calibracion-t09-t11+calibracion-t09-t11-b'


# --- provenance.json (harness v5.2) --------------------------------------------------------------------

SMOKE = Path(__file__).parent / 'datos' / 'rootshift-smoke' / 'smoke-haiku-registro-1'


def _smoke(tmp_path, nombre='smoke', **provenance):
    d = tmp_path / nombre
    shutil.copytree(SMOKE, d)
    prov = json.loads((d / 'provenance.json').read_text(encoding='utf-8'))
    (d / 'provenance.json').write_text(json.dumps({**prov, **provenance}), encoding='utf-8')
    return d


def _fila(tmp_path, nombre='smoke'):
    return comparar.leer_corridas(tmp_path).set_index('corrida').loc[nombre]


def test_smoke_real_queda_afuera_por_el_harness():
    fila = comparar.leer_corridas(SMOKE.parent).set_index('corrida').loc['smoke-haiku-registro-1']
    assert fila.brazo == 'B' and fila.tarea == '03-us-registro'
    assert fila.estado == 'fuera por el harness'
    assert 'excluded_from_comparisons' in fila.motivo and 'Smoke test' in fila.motivo
    # La base del v5.2 es un objeto: se compara por su commit.
    assert fila.base == '7715221b1fec07ade068c8b3f099a2e6ac3789b3'


def test_smoke_afuera_no_frena_la_comparacion():
    res = comparar.comparar(comparar.leer_corridas(SMOKE.parent), 'A', 'B')
    assert not any('smoke-haiku-registro-1' in b for b in res['bloqueos'])
    assert "el brazo 'B' no tiene corridas que entren" in res['bloqueos']


def test_corrio_y_no_excluida_entra(tmp_path):
    _smoke(tmp_path, excluded_from_comparisons=False)
    fila = _fila(tmp_path)
    assert fila.estado == 'entra' and fila.exito == 1 and fila.prov_status == 'corrió'


def test_corrio_y_fallo_las_evals_entra_con_exito_0(tmp_path):
    d = _smoke(tmp_path, excluded_from_comparisons=False)
    _editar_jsonl(d / 'post-eval' / 'index.jsonl', lambda e: {**e, 'verdict': 'fail', 'passed': 7, 'failed': 3})
    fila = _fila(tmp_path)
    assert fila.estado == 'entra' and fila.exito == 0 and fila.escenarios_pasados == 7


@pytest.mark.parametrize('status, estado', [('no-corrió', 'no corrió'), ('cortada por cuota', 'cortada por cuota')])
def test_no_corrio_y_cortada_por_cuota_quedan_afuera(tmp_path, status, estado):
    _smoke(tmp_path, status=status, excluded_from_comparisons=False, reason='la cuota semanal',
           retry_of='smoke-haiku-registro-0')
    fila = _fila(tmp_path)
    assert fila.estado == estado
    assert f"status '{status}'" in fila.motivo and 'la cuota semanal' in fila.motivo
    assert 'retry_of: smoke-haiku-registro-0' in fila.motivo


def test_un_reintento_por_infraestructura_entra_en_lugar_de_la_caida(tmp_path):
    # Pasó en el Bloque 2 de Rootshift: exp-b2-filtrar-B-r3 se cortó y la reemplazó su retry1.
    _smoke(tmp_path, 'r3', status='otra cosa', excluded_from_comparisons=True, reason='se cortó')
    _smoke(tmp_path, 'r3-retry1', status='reintento-infra', excluded_from_comparisons=False, retry_of='r3')
    assert _fila(tmp_path, 'r3').estado == 'fuera por el harness'
    fila = _fila(tmp_path, 'r3-retry1')
    assert fila.estado == 'entra' and fila.exito == 1
    assert 'reintento-infra' in fila.motivo and 'retry_of: r3' in fila.motivo


def test_reintento_como_lo_anota_el_harness(tmp_path):
    # Las etiquetas reales del Bloque 2: la caída lleva "reintento-infra" y el reintento, "corrió".
    _smoke(tmp_path, 'r3', status='reintento-infra', excluded_from_comparisons=True, reason='se cortó')
    _smoke(tmp_path, 'r3-retry1', status='corrió', excluded_from_comparisons=False, retry_of='r3')
    assert _fila(tmp_path, 'r3').estado == 'fuera por el harness'
    fila = _fila(tmp_path, 'r3-retry1')
    assert fila.estado == 'entra' and fila.motivo == 'reemplaza a r3'


def test_un_reintento_excluido_queda_afuera(tmp_path):
    _smoke(tmp_path, status='reintento-infra', excluded_from_comparisons=True, retry_of='r3')
    assert _fila(tmp_path).estado == 'fuera por el harness'


@pytest.mark.parametrize('campo, status', [('retry_of', 'reintento-infra'), ('replaces_rep', 'corrió')])
def test_una_rep_y_la_que_reemplaza_no_entran_juntas(tmp_path, campo, status):
    _smoke(tmp_path, 'r3', excluded_from_comparisons=False)
    _smoke(tmp_path, 'r3-bis', status=status, excluded_from_comparisons=False, **{campo: 'r3'})
    fila = _fila(tmp_path, 'r3-bis')
    assert fila.estado == 'error' and 'contaría dos veces' in fila.motivo
    # Sacar una de las dos a mano lo resuelve.
    df = comparar.leer_corridas(tmp_path, excluir={'r3': 'se cayó'}).set_index('corrida')
    assert df.loc['r3-bis', 'estado'] == 'entra'


@pytest.mark.parametrize('status, dice', [('otra cosa', 'no es un status del plan'), (None, 'no es un status del plan'),
                                          ('reintento-infra', 'no dice a qué rep reemplaza')])
def test_un_status_que_no_se_entiende_frena(tmp_path, status, dice):
    _smoke(tmp_path, status=status, excluded_from_comparisons=False)
    fila = _fila(tmp_path)
    assert fila.estado == 'error' and dice in fila.motivo


def test_no_corrio_sin_ledger_se_lista_con_su_story(tmp_path):
    d = _smoke(tmp_path, status='no-corrió', excluded_from_comparisons=False)
    shutil.rmtree(d / 'ledger')
    fila = _fila(tmp_path)
    assert fila.estado == 'no corrió' and fila.tarea == '03-us-registro' and fila.brazo == 'B'


def test_corrio_sin_entregar_entra_con_exito_0_y_sin_eficiencia(tmp_path):
    # Pasó en los Bloques 4 a 6 de Rootshift: la sesión frenó en la revisión previa y terminó sin outcome.
    d = _smoke(tmp_path, excluded_from_comparisons=False)
    (d / 'ledger' / 'outcomes.jsonl').unlink()
    fila = _fila(tmp_path)
    assert fila.estado == 'entra' and fila.exito == 0 and not fila.entrego
    assert fila[['costo_usd', 'tokens_entrada', 'tokens_salida', 'pasos', 'duracion_s']].isna().all()
    assert fila.gasto_usd == pytest.approx(0.268, abs=0.001) and 'no entregó' in fila.motivo
    assert fila.tarea == '03-us-registro' and fila.modelo_ok


@pytest.mark.parametrize('borrar, falta', [('claude-session.stream.jsonl', 'el resultado final'),
                                           ('post-eval', 'la eval independiente'),
                                           ('ledger/telemetry.jsonl', 'la fila effort')])
def test_sin_outcome_y_sin_pruebas_de_que_termino_frena(tmp_path, borrar, falta):
    d = _smoke(tmp_path, excluded_from_comparisons=False)
    (d / 'ledger' / 'outcomes.jsonl').unlink()
    shutil.rmtree(d / borrar) if (d / borrar).is_dir() else (d / borrar).unlink()
    fila = _fila(tmp_path)
    assert fila.estado in comparar.BLOQUEAN and 'no hay outcome' in fila.motivo and falta in fila.motivo


def test_el_informe_avisa_que_hubo_corridas_sin_entregar(tmp_path):
    for i, (brazo, modelo_entrego) in enumerate([('A', True), ('B', False)]):
        d = _smoke(tmp_path, brazo, excluded_from_comparisons=False, arm=brazo)
        arranque = json.loads((d / 'run-start.json').read_text(encoding='utf-8'))
        (d / 'run-start.json').write_text(json.dumps({**arranque, 'arm': brazo}), encoding='utf-8')
        if not modelo_entrego:
            (d / 'ledger' / 'outcomes.jsonl').unlink()
    res = comparar.comparar(comparar.leer_corridas(tmp_path), 'A', 'B')
    assert not res['bloqueos']
    assert res['sin_entrega']['por_brazo'] == {'A': 0, 'B': 1}
    assert res['sin_entrega']['stories_sin_eficiencia'] == ['03-us-registro']
    assert 'terminaron sin entregar' in comparar.a_markdown(res)
    assert json.loads(comparar.a_json(res))['veredicto']['veredicto'] == 'sin conclusión'


@pytest.mark.parametrize('falla, exito, pasados', [(None, 1, 10), ('06-ev-filtrar-salas', 0, 10),
                                                   ('06-ev-registro', 0, 3)])
def test_el_exito_mira_la_eval_de_la_story_y_las_de_regresion(tmp_path, falla, exito, pasados):
    # post-eval trae la eval de la story primero y las de regresión después.
    d = _smoke(tmp_path, excluded_from_comparisons=False)
    indice = d / 'post-eval' / 'index.jsonl'
    story = json.loads(indice.read_text(encoding='utf-8').splitlines()[0])
    filas = [story, {**story, 'eval': '06-ev-filtrar-salas', 'passed': 7, 'total': 7}]
    filas = [{**f, 'verdict': 'fail', 'passed': 3} if f['eval'] == falla else f for f in filas]
    indice.write_text('\n'.join(map(json.dumps, filas)) + '\n', encoding='utf-8')
    fila = _fila(tmp_path)
    assert fila.exito == exito and fila.escenarios_pasados == pasados and fila.escenarios == 10


def test_brazo_distinto_entre_run_start_y_provenance_frena(tmp_path):
    _smoke(tmp_path, excluded_from_comparisons=False, arm='Ap')
    fila = _fila(tmp_path)
    assert fila.estado == 'error' and "'B' en run-start.json y 'Ap' en provenance.json" in fila.motivo


def test_excluir_a_mano_gana_sobre_el_provenance(tmp_path):
    _smoke(tmp_path)
    fila = comparar.leer_corridas(tmp_path, excluir={'smoke': 'la saco yo'}).set_index('corrida').loc['smoke']
    assert fila.estado == 'excluida' and fila.motivo == 'la saco yo'


def test_cada_fact_registra_su_estatus_epistemico(ab):
    res = comparar.comparar(_leer(ab), 'A', 'B')
    facts = json.loads(comparar.a_json(res))['facts']
    assert len(facts) == 6
    assert {f['estatus_epistemico'] for f in facts} == {'observación'}
    assert 'Todos los facts son observaciones' in comparar.a_markdown(res)


def test_cada_fact_cita_las_corridas_que_uso(ab):
    """Trazabilidad: los identificadores citados son los de las corridas de entrada, ni más ni menos."""
    corridas = _leer(ab)
    for f in comparar.comparar(corridas, 'A', 'B')['facts']:
        for brazo in ('A', 'B'):
            assert f['run_ids'][brazo] == sorted(corridas.run_id[corridas.brazo == brazo])


def test_los_informes_finales_citan_corridas_que_existen():
    raiz = Path(__file__).parents[1]
    informes = sorted((raiz / 'resultados' / 'comparaciones' / 'final').glob('*.json'))
    assert len(informes) == 5
    for archivo in informes:
        informe = json.loads(archivo.read_text(encoding='utf-8'))
        for f in informe['facts']:
            for brazo, ids in f['run_ids'].items():
                assert len(set(ids)) == 75
                for i in ids:
                    meta = json.loads((raiz.parent / 'banco' / 'corridas' / 'final' / i / 'corrida.json')
                                      .read_text(encoding='utf-8'))
                    assert (meta['id'], meta['version']) == (i, brazo)
