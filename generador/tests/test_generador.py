"""Propiedades del generador que se cumplen por construcción (capítulo 4, sección 4.6).

Si alguna falla, es un defecto del código, no un resultado.
"""
import numpy as np
import pandas as pd
import pytest

from formato import COLUMNAS, validar
from generador import _valor, comparar, veredicto
from rivales import agentrial, veredicto_de_medias


def corridas(tareas=30, repeticiones=4, efecto_costo=1.0, semilla=0):
    """Dos versiones sobre las mismas tareas. B multiplica el costo de cada corrida por `efecto_costo`."""
    rng = np.random.default_rng(semilla)
    filas = []
    for t in range(tareas):
        base, tasa = rng.lognormal(0, 1), rng.uniform(0.2, 0.8)
        for version, factor in [('A', 1.0), ('B', efecto_costo)]:
            for r in range(1, repeticiones + 1):
                ruido = rng.lognormal(0, 0.2)
                filas.append(dict(version=version, tarea=f't{t}', repeticion=r, exito=float(rng.random() < tasa),
                                  costo_usd=base * factor * ruido, tokens_entrada=1e5 * base * ruido,
                                  tokens_salida=1e4 * base * ruido, pasos=round(30 * base * ruido) + 1,
                                  duracion_s=60 * base * ruido))
    return pd.DataFrame(filas)[COLUMNAS]


def copia_de_a(df, factor_costo=1.0, **factores):
    """B idéntica a A, salvo el costo multiplicado por `factor_costo` y cada métrica de `factores`
    por su factor: toda diferencia por tarea es exacta."""
    a = df[df.version == 'A']
    factores = dict(costo_usd=factor_costo, **factores)
    b = a.assign(version='B', **{m: a[m] * f for m, f in factores.items()})
    return pd.concat([a, b], ignore_index=True)


def test_la_misma_entrada_da_los_mismos_facts():
    df = corridas()
    pd.testing.assert_frame_equal(comparar(df, 'A', 'B'), comparar(df.sample(frac=1, random_state=1), 'A', 'B'))


def test_un_efecto_grande_se_informa_como_diferencia_con_su_signo():
    facts = comparar(corridas(efecto_costo=1.5), 'A', 'B').set_index('metrica')
    assert facts.loc['costo_usd', 'estado'] == 'diferencia'
    assert facts.loc['costo_usd', 'efecto'] == pytest.approx(np.log(1.5), abs=0.1)


def test_sin_ningun_cambio_todo_es_equivalencia():
    facts = comparar(copia_de_a(corridas()), 'A', 'B')
    assert (facts.estado == 'equivalencia').all()


def test_la_diferencia_gana_a_la_equivalencia():
    # Un 2 % exacto en todas las tareas: el test rechaza y el intervalo queda dentro del margen del 10 %.
    facts = comparar(copia_de_a(corridas(), factor_costo=1.02), 'A', 'B').set_index('metrica')
    assert facts.loc['costo_usd', 'estado'] == 'diferencia'


@pytest.mark.parametrize('exito, dice', [(1.0, 'todas las corridas'), (0.0, 'ninguna corrida')])
def test_sin_variacion_en_el_exito_no_se_declara_equivalencia(exito, dice):
    facts = comparar(corridas().assign(exito=exito), 'A', 'B').set_index('metrica')
    assert facts.loc['exito', 'estado'] == 'no concluyente'
    assert dice in facts.loc['exito', 'texto']


@pytest.mark.parametrize('efecto_costo', [1.0, 1.5])
def test_el_texto_dice_los_numeros_del_fact(efecto_costo):
    for f in comparar(corridas(efecto_costo=efecto_costo), 'A', 'B').itertuples():
        assert f'{f.n_tareas} tareas' in f.texto
        if f.estado == 'equivalencia':
            assert _valor(f, f.ic90_inf) in f.texto and _valor(f, f.ic90_sup) in f.texto
        else:
            assert _valor(f, f.ic_inf) in f.texto and _valor(f, f.ic_sup) in f.texto
        if f.estado == 'diferencia':
            assert _valor(f, f.efecto, signo=False) in f.texto
            assert ('sube' in f.texto) == (f.efecto > 0)


def test_validar_rechaza_columnas_faltantes_y_corridas_repetidas():
    df = corridas(tareas=2)
    with pytest.raises(ValueError, match='Faltan columnas'):
        validar(df.drop(columns='pasos'))
    with pytest.raises(ValueError, match='misma versión, tarea y repetición'):
        validar(pd.concat([df, df.head(1)]))


def test_agentrial_necesita_varias_corridas_por_version():
    # Con dos corridas por versión ningún test por tarea baja de p = 0,19: no declara nada, ni con un efecto enorme.
    assert (agentrial(corridas(repeticiones=2, efecto_costo=3.0), 'A', 'B').estado == 'sin cambio').all()
    con_diez = agentrial(corridas(repeticiones=10, efecto_costo=3.0), 'A', 'B').set_index('metrica')
    assert con_diez.loc['costo_usd', 'estado'] == 'diferencia'


def test_veredicto_sin_ningun_cambio_son_equivalentes():
    assert veredicto(comparar(copia_de_a(corridas()), 'A', 'B'), 'A', 'B')['veredicto'] == 'equivalentes'


@pytest.mark.parametrize('factor, esperado', [(0.5, 'b domina'), (1.5, 'a domina')])
def test_un_solo_cambio_es_una_dominancia(factor, esperado):
    v = veredicto(comparar(copia_de_a(corridas(), factor_costo=factor), 'A', 'B'), 'A', 'B')
    assert v['veredicto'] == esperado
    assert 'el costo' in v['texto'] and '30 tareas' in v['texto']


def test_cambios_en_direcciones_opuestas_son_un_trade_off():
    v = veredicto(comparar(copia_de_a(corridas(), factor_costo=0.5, duracion_s=1.5), 'A', 'B'), 'A', 'B')
    assert v['veredicto'] == 'trade-off'
    assert v['mejoran'] == ['costo_usd'] and v['empeoran'] == ['duracion_s']
    assert 'el costo' in v['texto'] and 'la duración' in v['texto']


def test_invertir_las_versiones_invierte_el_veredicto():
    inverso = {'b domina': 'a domina', 'a domina': 'b domina'}
    for factores in [dict(factor_costo=0.5), dict(factor_costo=1.5), dict(factor_costo=0.5, pasos=1.5)]:
        df = copia_de_a(corridas(), **factores)
        ida = veredicto(comparar(df, 'A', 'B'), 'A', 'B')['veredicto']
        vuelta = veredicto(comparar(df, 'B', 'A'), 'B', 'A')['veredicto']
        assert vuelta == inverso.get(ida, ida)


@pytest.mark.parametrize('exito, dice', [(1.0, 'todas las corridas'), (0.0, 'ninguna corrida')])
def test_el_exito_no_entra_en_la_eficiencia_y_se_informa_como_guarda(exito, dice):
    v = veredicto(comparar(copia_de_a(corridas().assign(exito=exito), factor_costo=0.5), 'A', 'B'), 'A', 'B')
    assert v['veredicto'] == 'b domina'
    assert v['guarda'] == 'sin variación' and dice in v['texto_guarda']


@pytest.mark.parametrize('cambio, guarda', [(1.0, 'mejora'), (0.0, 'empeora')])
def test_la_guarda_informa_un_cambio_en_el_exito_sin_tocar_la_eficiencia(cambio, guarda):
    df = copia_de_a(corridas())
    df.loc[df.version == 'B', 'exito'] = cambio
    v = veredicto(comparar(df, 'A', 'B'), 'A', 'B')
    assert v['veredicto'] == 'equivalentes'
    assert v['guarda'] == guarda and 'puntos' in v['texto_guarda']


def test_la_guarda_es_equivalente_si_el_exito_no_cambia():
    v = veredicto(comparar(copia_de_a(corridas()), 'A', 'B'), 'A', 'B')
    assert v['guarda'] == 'equivalente'


def test_un_veredicto_falso_necesita_un_fact_de_diferencia():
    # Sin diferencias no hay dominancia ni trade-off: solo equivalentes o sin conclusión.
    # Por eso, en una A/A, los veredictos falsos no pueden superar a los informes con algún fact falso.
    vistos = set()
    for semilla in range(40):
        facts = comparar(corridas(tareas=8, semilla=semilla), 'A', 'B')
        v = veredicto(facts, 'A', 'B')['veredicto']
        vistos.add(v)
        if (facts.estado != 'diferencia').all():
            assert v in ('equivalentes', 'sin conclusión')
    assert 'sin conclusión' in vistos


@pytest.mark.parametrize('factor', [1.0, 0.95, 0.5])
def test_con_una_sola_tarea_no_hay_conclusion(factor):
    # Pasó con el Bloque 1 de Rootshift (una story): la A/A salía "b domina" con diferencias en todo.
    df = copia_de_a(corridas(tareas=1), factor_costo=factor)
    df.loc[df.version == 'B', 'duracion_s'] *= 0.9
    facts = comparar(df, 'A', 'B')
    assert (facts.estado == 'no concluyente').all()
    assert facts.q.min() >= 0.05
    v = veredicto(facts, 'A', 'B')
    assert v['veredicto'] == 'sin conclusión' and 'al menos 2' in v['texto']
    assert all('nan' not in t for t in facts.texto)


def test_con_una_sola_tarea_la_guarda_del_exito_queda_incierta():
    df = copia_de_a(corridas(tareas=1))
    df.loc[df.version == 'B', 'exito'] = 1 - df.loc[df.version == 'B', 'exito']
    df.loc[df.version == 'A', 'exito'] = [0.0, 1.0, 0.0, 1.0]
    v = veredicto(comparar(df, 'A', 'B'), 'A', 'B')
    assert v['guarda'] == 'incierto' and 'al menos 2' in v['texto_guarda']


def test_el_veredicto_cuenta_las_tareas_con_eficiencia():
    # Tareas con éxito medido pero sin entrega: no suman a la eficiencia ni a su cuenta de tareas.
    df = copia_de_a(corridas(tareas=6), factor_costo=0.5)
    df.loc[(df.version == 'B') & df.tarea.isin(['t0', 't1']), [c for c in COLUMNAS[4:]]] = np.nan
    facts = comparar(df, 'A', 'B').set_index('metrica', drop=False)
    assert facts.loc['exito', 'n_tareas'] == 6 and facts.loc['costo_usd', 'n_tareas'] == 4
    assert '(4 tareas)' in veredicto(facts, 'A', 'B')['texto']


def test_con_dos_tareas_ya_hay_test():
    facts = comparar(copia_de_a(corridas(tareas=2), factor_costo=0.5), 'A', 'B').set_index('metrica')
    assert facts.loc['costo_usd', 'estado'] == 'diferencia'


@pytest.mark.parametrize('factores, esperado', [(dict(factor_costo=0.5), 'b domina'),
                                                 (dict(factor_costo=0.5, duracion_s=1.5), 'trade-off')])
def test_el_rival_califica_con_la_misma_regla(factores, esperado):
    assert veredicto_de_medias(copia_de_a(corridas(), **factores), 'A', 'B')['veredicto'] == esperado
