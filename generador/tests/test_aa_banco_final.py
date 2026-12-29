"""El A/A del banco: los cortes, los controles y el resultado con datos simulados."""
import numpy as np
import pandas as pd
import pytest

import aa_banco_final as aa
from formato import METRICAS


def banco(deriva=0.0, semilla=1):
    rng = np.random.default_rng(semilla)
    filas = []
    for t in range(15):
        base = rng.normal(0, 0.5)
        for r in range(1, 11):
            e = rng.normal(0, 0.12, 5)
            filas.append(dict(corrida=f'T{t + 1:02d}-A-{r:02d}', version='A', tarea=f'T{t + 1:02d}', repeticion=r,
                              exito=1.0, **{m: np.exp(base + deriva * r + e[i]) for i, m in enumerate(aa.CONTINUAS)},
                              modelo_ok=True, toco_banco=False, claude_code='2.1.312'))
    return pd.DataFrame(filas)


@pytest.mark.parametrize('corte', ['fijo', 'temporal', 'equilibrado'])
def test_cinco_contra_cinco(corte):
    x = aa.partir(banco(), corte, np.random.default_rng(1))
    assert (x.groupby(['tarea', 'version']).size() == 5).all()
    assert x.version.nunique() == 2


def test_equilibrado_separa_cada_par_de_rondas():
    x = aa.partir(banco(), 'equilibrado', np.random.default_rng(1))
    assert (x.groupby(['tarea', (x.repeticion - 1) // 2]).version.nunique() == 2).all()


def test_revisar():
    df = banco()
    assert aa.revisar(df) == []
    assert aa.revisar(df.iloc[1:])
    assert aa.revisar(df.assign(toco_banco=True))
    assert aa.revisar(df.assign(modelo_ok=False))
    assert aa.revisar(df.assign(version='B'))


def test_pendiente_encuentra_la_deriva():
    p = aa.pendientes(banco(deriva=0.05)).set_index('metrica')
    assert np.allclose(p.pendiente, 0.05, atol=0.015)
    assert (p.p < 0.001).all()


def test_recalculo_coincide_y_no_depende_de_los_procesos(monkeypatch):
    monkeypatch.setattr(aa, 'SUBCONJUNTOS', 10)
    a = aa.analizar(banco(), cortes_aa=30, cortes_plantados=1, procesos=1)
    b = aa.analizar(banco(), cortes_aa=30, cortes_plantados=1, procesos=2)
    assert 'coincide con el generador' in a and 'NO COINCIDE' not in a
    assert a == b
    assert set(METRICAS) >= set(aa.CONTINUAS)
