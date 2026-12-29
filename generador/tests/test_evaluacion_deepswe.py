"""La evaluación por mitades: controles antes de correr y cálculo completo con corridas inventadas."""
import hashlib
import json
from types import SimpleNamespace

import pandas as pd
import pytest

import aa_deepswe
import evaluacion_deepswe as ev
import intervalos
from test_generador import corridas


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    """Datos, división y git falsos: ningún test lee los datos reales."""
    datos, division = tmp_path / 'trials.json', tmp_path / 'division.json'
    datos.write_bytes(b'{}')
    division.write_text(json.dumps({'sha256_trials': hashlib.sha256(b'{}').hexdigest()}))
    monkeypatch.setattr(ev.deepswe, 'RUTA', datos)
    monkeypatch.setattr(ev, 'DIVISION', division)
    fallan = set()
    monkeypatch.setattr(ev, 'git', lambda *a: SimpleNamespace(returncode=int(bool(fallan & set(a))), stdout=''))
    return SimpleNamespace(salida=tmp_path, datos=datos, fallan=fallan)


def test_sin_problemas_corre(entorno):
    assert ev.problemas('prueba', entorno.salida) == []


def test_no_se_repite_la_prueba_pero_si_el_ensayo(entorno):
    (entorno.salida / 'resumen.txt').write_text('x')
    assert 'una sola vez' in ev.problemas('prueba', entorno.salida)[0]
    assert ev.problemas('desarrollo', entorno.salida) == []


@pytest.mark.parametrize('falla, texto', [(ev.ETIQUETA, 'congelado'), ('ls-files', 'commit'), ('HEAD', 'commit')])
def test_la_prueba_exige_codigo_congelado_y_plan_registrado(entorno, falla, texto):
    entorno.fallan.add(falla)
    motivos = ev.problemas('prueba', entorno.salida)
    assert len(motivos) == 1 and texto in motivos[0]


def test_otros_datos_no_corren(entorno):
    entorno.datos.write_bytes(b'otro')
    for mitad in ('desarrollo', 'prueba'):
        assert 'trials.json' in ev.problemas(mitad, entorno.salida)[0]


def test_elegir_deja_solo_esas_configuraciones_y_celdas_completas():
    df = corridas(tareas=5)
    una = sorted(df.version.unique())[0]
    tarea = df.tarea.iloc[0]
    df = df.drop(df[(df.version == una) & (df.tarea == tarea)].index[0])
    x = ev.elegir(df, [una])
    assert set(x.version) == {una}
    assert tarea not in set(x.tarea) and x.tarea.nunique() == 4
    with pytest.raises(ValueError):
        ev.elegir(df, [una, 'no existe'])


def test_calculo_completo(tmp_path, monkeypatch):
    monkeypatch.setattr(aa_deepswe, 'EFECTOS', [('costo_usd', 0.2), ('exito', 0.2)])
    monkeypatch.setattr(aa_deepswe.correr, '__defaults__', ([None, 15], 2, 1, True))
    for nombre, valor in dict(REPLICAS=20, SUBCONJUNTOS=5, SALIDA=tmp_path, rng=None).items():
        monkeypatch.setattr(intervalos, nombre, valor)
    df = corridas(tareas=20).astype({'pasos': float})
    texto = ev.parte_principal(df, tmp_path)
    assert 'Medidas principales' in texto and 'Diferencia absoluta media' in texto
    assert 'Ejemplo de informe' not in texto
    assert 'Sensibilidad al margen' in texto
    t = ev.principales(pd.read_csv(tmp_path / 'intervalos.csv'))
    assert len(t) == 4 and t.resultado.notna().all()
