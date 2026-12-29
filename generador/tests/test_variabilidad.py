"""Los componentes de la variabilidad, contra datos simulados con componentes conocidos."""
import numpy as np

import variabilidad as va


def simular(rng, n=15, r=5, tarea=0.5, inter=0.1, rep=0.15):
    t = rng.normal(0, tarea, (n, 1))
    return [t + rng.normal(0, inter, (n, 1)) + rng.normal(0, rep, (n, r)) + efecto for efecto in (0, 0.7)]


def test_recupera_los_componentes():
    rng = np.random.default_rng(1)
    media = np.mean([va.componentes(*simular(rng)) for _ in range(4000)], axis=0)
    assert np.allclose(media, [0.25, 0.01, 0.0225], rtol=0.05)


def test_coincide_con_el_anova():
    a, b = simular(np.random.default_rng(2))
    x = np.stack([a, b])  # versión × tarea × repetición
    v, n, r = x.shape
    celda, tarea, version, total = x.mean(2), x.mean((0, 2)), x.mean((1, 2)), x.mean()
    ms_t = v * r * ((tarea - total) ** 2).sum() / (n - 1)
    ms_i = r * ((celda - tarea - version[:, None] + total) ** 2).sum() / ((n - 1) * (v - 1))
    ms_e = ((x - celda[..., None]) ** 2).sum() / (v * n * (r - 1))
    assert np.allclose(va.componentes(a, b), [(ms_t - ms_i) / (v * r), (ms_i - ms_e) / r, ms_e])


def test_sin_interaccion_el_test_rechaza_el_5_por_ciento():
    rng = np.random.default_rng(3)
    p = np.array([va.p_interaccion(*simular(rng, inter=0)) for _ in range(4000)])
    assert abs((p < 0.05).mean() - 0.05) < 0.012


def test_las_partes_suman_uno():
    assert np.isclose(va.partes(np.array([0.3, -0.01, 0.1])).sum(), 1)
