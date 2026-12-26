"""Propiedades de la división de DeepSWE en desarrollo y prueba, con configuraciones inventadas."""
import pandas as pd
import pytest

import division_deepswe
from division_deepswe import PROVEEDORES, cargar_division, dividir, proveedor

# Configuraciones por modelo: varios tamaños por proveedor, para que las mitades no salgan parejas solas.
MODELOS = {'claude-a': 5, 'claude-b': 5, 'claude-c': 1, 'gpt-a': 4, 'gpt-b': 2, 'gpt-c': 5, 'gpt-d': 1,
           'gemini-a': 3, 'gemini-b': 1, 'kimi-a': 1, 'grok-a': 4, 'qwen-a': 1, 'glm-a': 2}
CONFIGURACIONES = pd.DataFrame([(f'{m}_{i}', m) for m, n in MODELOS.items() for i in range(n)],
                               columns=['version', 'modelo'])
SEMILLAS = range(20)


@pytest.mark.parametrize('semilla', SEMILLAS)
def test_cada_configuracion_queda_en_una_sola_mitad(semilla):
    desarrollo, prueba = dividir(CONFIGURACIONES, semilla)
    assert sorted(desarrollo + prueba) == sorted(CONFIGURACIONES.version)


@pytest.mark.parametrize('semilla', SEMILLAS)
def test_un_modelo_no_se_parte(semilla):
    desarrollo, _ = dividir(CONFIGURACIONES, semilla)
    assert (CONFIGURACIONES.version.isin(desarrollo).groupby(CONFIGURACIONES.modelo).nunique() == 1).all()


def test_la_misma_entrada_da_la_misma_division():
    assert dividir(CONFIGURACIONES) == dividir(CONFIGURACIONES)
    assert dividir(CONFIGURACIONES) == dividir(CONFIGURACIONES.sample(frac=1, random_state=1))


@pytest.mark.parametrize('semilla', SEMILLAS)
def test_las_mitades_quedan_parejas_en_cada_proveedor(semilla):
    desarrollo, _ = dividir(CONFIGURACIONES, semilla)
    c = CONFIGURACIONES.assign(proveedor=CONFIGURACIONES.modelo.map(proveedor),
                               desarrollo=CONFIGURACIONES.version.isin(desarrollo))
    assert set(c.proveedor) == set(PROVEEDORES)
    for _, x in c.groupby('proveedor'):
        diferencia = abs(x.desarrollo.sum() - (~x.desarrollo).sum())
        assert diferencia <= x.groupby('modelo').size().max()


def test_no_acepta_metricas():
    with pytest.raises(ValueError):
        dividir(CONFIGURACIONES.assign(exito=1.0))


def test_no_pisa_una_division_existente(tmp_path):
    salida = tmp_path / 'division.json'
    salida.write_text('no tocar', encoding='utf-8')
    with pytest.raises(SystemExit):
        division_deepswe.main(salida)
    assert salida.read_text(encoding='utf-8') == 'no tocar'


def test_se_guarda_y_se_vuelve_a_cargar(tmp_path, monkeypatch):
    trials = tmp_path / 'trials.json'
    trials.write_text('{}', encoding='utf-8')
    monkeypatch.setattr(division_deepswe.deepswe, 'RUTA', trials)
    monkeypatch.setattr(division_deepswe.deepswe, 'cargar', lambda: CONFIGURACIONES.assign(exito=1.0))
    division_deepswe.main(tmp_path / 'division.json')
    assert cargar_division(tmp_path / 'division.json') == dividir(CONFIGURACIONES)
