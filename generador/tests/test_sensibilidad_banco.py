"""El costo sin descuento de caché y los márgenes de la sección 5.4.3."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import claude_code
import generador
import sensibilidad_banco as sb

FINAL = Path(__file__).parents[2] / 'banco' / 'corridas' / 'final'


@pytest.fixture(scope='module')
def final():
    corridas, llamadas, _ = claude_code.cargar(FINAL)
    return corridas, llamadas


def _llamada(**kw):
    base = dict(corrida='x', modelo='claude-sonnet-5-5', tokens_entrada=0, tokens_cache_escritura=0,
                tokens_cache_lectura=0, tokens_salida=0)
    return pd.DataFrame([dict(base, **kw)])


def test_los_precios_reproducen_el_costo_de_claude_code(final):
    _, llamadas = final
    assert len(llamadas) == 7324
    assert sb.costo_con_cache(llamadas) == pytest.approx(llamadas.costo_usd.to_numpy(), rel=1e-6)


def test_sin_descuento_todos_los_tokens_de_entrada_cuestan_igual():
    costos = [sb.costo_sin_cache(_llamada(**{t: 1_000_000}))[0] for t in sb.TOKENS]
    assert costos == pytest.approx([2, 2, 2, 10])


def test_un_modelo_sin_precio_es_un_error():
    with pytest.raises(ValueError, match='otro-modelo'):
        sb.costo_sin_cache(_llamada(modelo='otro-modelo'))


def test_si_los_precios_no_coinciden_no_se_recalcula(final):
    corridas, llamadas = final
    with pytest.raises(ValueError, match='no reproduce'):
        sb.sin_descuento(corridas, llamadas.assign(costo_usd=llamadas.costo_usd * 1.01))


def test_solo_cambia_el_costo(final):
    corridas, llamadas = final
    sin = sb.sin_descuento(corridas, llamadas)
    pd.testing.assert_frame_equal(sin.drop(columns='costo_usd'), corridas.drop(columns='costo_usd'))


def test_los_margenes_se_restauran():
    antes = dict(generador.MARGEN)
    with pytest.raises(RuntimeError), sb.margenes(0.1, 0.2):
        assert generador.MARGEN['log'] == pytest.approx(np.log(1.2))
        raise RuntimeError
    assert generador.MARGEN == antes
