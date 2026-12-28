"""Prueba de humo de la validación con pocas tareas, con corridas inventadas."""
import aa_deepswe
import aa_pocas_tareas
from formato import METRICAS
from test_generador import corridas


def test_informes_de_tres_tareas():
    df = corridas(tareas=8).astype({'pasos': float})  # como en DeepSWE: plantar un efecto no redondea los pasos
    aa, plantados, _, _, veredictos = aa_deepswe.correr(df, tareas=[3], repartos_aa=2, repartos_plantados=1,
                                                        por_orden=False)
    for tabla in (aa, plantados, veredictos):
        assert set(tabla.n_tareas) == {'3'}
    for tabla in (aa, plantados):
        assert (tabla.groupby('informe').metrica.nunique() == len(METRICAS)).all()
        assert (tabla.groupby('informe').size() == 6).all()
    assert set(aa.diseno) == {'A/A equilibrado'}
    assert aa.informe.nunique() == 2 * 2  # dos configuraciones por dos repartos

    intervalos = aa_pocas_tareas.intervalos_aa(aa, replicas=50)
    assert len(intervalos) == 3
    assert (intervalos.ic95_inf <= intervalos.estimacion).all()
    assert (intervalos.estimacion <= intervalos.ic95_sup).all()
    texto = aa_pocas_tareas.resumir(df, aa, plantados, veredictos)
    assert '2 corridas por versión' in texto and 'Ejemplo de informe' not in texto
