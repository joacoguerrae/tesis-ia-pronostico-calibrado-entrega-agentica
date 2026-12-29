"""Compara dos brazos de un experimento y escribe el informe en markdown y JSON.

Uso:

    python comparar.py <carpeta> [<carpeta> ...] --a A --b B [--b A2 ...] [--salida <carpeta>]
                       [--campo-brazo arm] [--campo-base base]
                       [--excluir <corrida>=<motivo> ...] [--eval-a-story <eval>=<story> ...]

Cada `<carpeta>` tiene una subcarpeta por corrida. Lee dos formatos, y los reconoce corrida por corrida:
- Rootshift: lo que entrega el harness del ORT Bot (ledger, reportes de la eval, stream de Claude Code),
  leído con `rootshift.py`.
- Banco Pulso: lo que deja `banco/herramientas/corredor.py` (una carpeta con `corrida.json`), leído con
  `claude_code.py`.
Sin `--salida`, los informes van a `resultados/comparaciones/<carpeta>/`, con el nombre de la carpeta de las
corridas (o de las carpetas, unidas con `+`). Cada `--b` es una comparación contra `--a`: con tres brazos (A, A' y B) se pide `--a A --b A' --b B` y
salen dos informes. Si los brazos corrieron en tandas aparte (como la calibración de T09 a T11), se pasan
las dos carpetas, y el control de orden intercalado lo va a marcar.

Se compara por brazo, no por versión: A y A' son la misma versión (el control A/A) y hay que poder
separarlas. En Rootshift, el brazo es la etiqueta que anota el harness en `run-start.json` (o, si no está,
en el evento run-start de la telemetría), en el campo `--campo-brazo` (por defecto `arm`). En el banco es
el campo `version` de `corrida.json` (A o B), salvo que se pida otro. La configuración de cada brazo
(modelo, esfuerzo y commit del método, o plantilla en el banco) se muestra al lado.

Qué pasa con cada corrida (regla fijada antes de ver datos, salvo lo que se aclara):
- entra: se leyó bien, es de uno de los dos brazos y usó el modelo declarado. Una corrida que falla la
  eval entra con éxito 0 y sus métricas: fallar es un resultado, no un motivo para sacarla.
- entra sin entregar (Rootshift v5.2): el harness dice que corrió, pero la sesión terminó sin cerrar la
  entrega (por ejemplo, frenó en la revisión previa). Cuenta con éxito 0 y no suma a la eficiencia: lo que
  gastó es lo que costó parar, no entregar. El informe lo avisa, porque la eficiencia queda calculada solo
  sobre lo entregado. Si no hay pruebas de que la sesión terminó sola y se midió, es un error y frena.
  El éxito 0 estaba en el plan del experimento; dejarla fuera de la eficiencia se decidió el 2026-12-18,
  después de ver que 10 de las 54 corridas habían parado sin entregar.
- no corrió: no hay outcome del delivery loop en Rootshift, o no hay evaluación en el banco (se cayó
  antes de terminar). Queda afuera y se lista.
- fuera por el harness (Rootshift v5.2): el `provenance.json` dice que la corrida no cuenta, porque su
  `status` es "no-corrió" o "cortada por cuota", o porque trae `excluded_from_comparisons: true`. Queda
  afuera y se lista con el motivo. Una rep que corrió y falló las evals tiene status "corrió": entra con
  éxito 0. Un reintento por infraestructura ("reintento-infra") es la rep que ocupa el lugar de la que se
  cayó: entra, y el informe dice a cuál reemplaza. Frenan como error: un status que no está en el plan, un
  reintento que no dice a cuál reemplaza, una rep que entra junto con la que reemplaza (contaría dos
  veces) y un brazo distinto al de `run-start.json`.
- excluida: la sacó a mano quien analiza, con `--excluir corrida=motivo`. El motivo queda en el informe.
- error, sin brazo o modelo distinto: la corrida existe pero no se puede usar tal cual. Frenan el
  informe hasta que se arregle el dato o se excluya la corrida con su motivo; nunca se descartan solas.

Los controles (mismo entorno, mismo pin y misma base por story, stories y reps parejas, orden
intercalado, costo presente y, en el banco, mismo experimento y ninguna corrida que tocó el banco) no
frenan: salen en el informe como ok, NO o sin dato. Pin y base no aplican al banco, donde cada tarea fija
la app de partida y los tests.

La comparación es la de `generador.comparar` y `generador.veredicto`, sin cambios.
"""
import argparse
import json
import math
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import claude_code
import generador
import rootshift
from formato import COLUMNAS, METRICAS

CAMPO_BRAZO = 'arm'
CAMPO_BRAZO_BANCO = 'version'
CAMPO_BASE = 'base'
# Sin --salida, los informes van acá y no a la carpeta de las corridas, para no mezclarlos con los datos.
COMPARACIONES = Path(__file__).resolve().parent / 'resultados' / 'comparaciones'
BLOQUEAN = ('error', 'sin brazo', 'modelo distinto')
# Los status del plan congelado de Rootshift. Cualquier otro frena: no se descarta lo que no se conoce.
STATUS_CUENTA = ('corrió', 'reintento-infra')
STATUS_AFUERA = {'no-corrió': 'no corrió', 'cortada por cuota': 'cortada por cuota'}
NOMBRE_METRICA = {m: generador.NOMBRES[m][0] for m in METRICAS}


# --- Carga ---------------------------------------------------------------------------------------------

def _run_start(carpeta):
    """Lo que anota el harness al arrancar: `run-start.json` y, debajo, el run-start de la telemetría."""
    datos = {}
    tel = next((e for e in rootshift._jsonl(rootshift.ubicar(carpeta, 'telemetria'))
                if e.get('kind') == 'run-start'), None)
    if tel:
        datos.update(tel)
    archivo = carpeta / 'run-start.json'
    if archivo.exists():
        datos.update(json.loads(archivo.read_text(encoding='utf-8')))
    return datos


def _base(valor):
    """La base como un valor comparable. En el harness v5.2 es un objeto: se identifica por su commit."""
    if isinstance(valor, dict):
        return valor.get('app_commit') or valor.get('app_branch') or json.dumps(valor, sort_keys=True)
    return valor


def _provenance(d):
    archivo = d / 'provenance.json'
    return json.loads(archivo.read_text(encoding='utf-8')) if archivo.exists() else None


def _por_provenance(prov):
    """Estado y motivo de la corrida según el harness: si entra, si queda afuera o si hay un error."""
    status = prov.get('status')
    detalle = '; '.join(f'{k}: {prov[k]}' for k in ('reason', 'quota_cutoff_reason', 'retry_of', 'replaces_rep')
                        if prov.get(k))
    dice = f'provenance: status {status!r}' + (f' ({detalle})' if detalle else '')
    if status in STATUS_AFUERA:
        return STATUS_AFUERA[status], dice
    if prov.get('excluded_from_comparisons') is True:
        motivo = prov.get('note') or prov.get('reason') or 'sin motivo anotado'
        return 'fuera por el harness', f'provenance: excluded_from_comparisons ({motivo})'
    if status not in STATUS_CUENTA:
        return 'error', f'{dice}: no es un status del plan'
    if status == 'reintento-infra':
        if not prov.get('retry_of'):
            return 'error', f'{dice}: no dice a qué rep reemplaza (retry_of)'
        return 'entra', dice
    # El harness v5.2 marca "corrió" al reintento que salió bien, y "reintento-infra" a la rep que se cayó.
    original = prov.get('retry_of') or prov.get('replaces_rep')
    return 'entra', f'reemplaza a {original}' if original else ''


def _contadas_dos_veces(df):
    """Marca como error la rep que entra junto con la que reemplaza: ocupan el mismo lugar del plan."""
    nombre = df.corrida.str.split('/').str[-1]
    entran = set(nombre[df.estado == 'entra'])
    for i in df.index[df.estado == 'entra']:
        for campo in ('retry_of', 'replaces_rep'):
            original = df.at[i, campo] if campo in df else None
            if isinstance(original, str) and original in entran:
                df.loc[i, ['estado', 'motivo']] = ['error', f'reemplaza a {original} ({campo}), que también entra: '
                                                            'contaría dos veces']


def _fila_rootshift(d, campo_brazo, campo_base, eval_a_story):
    campo = campo_brazo or CAMPO_BRAZO
    inicio = _run_start(d)
    prov = _provenance(d)
    fila = dict(formato='rootshift', brazo=inicio.get(campo), base=_base(inicio.get(campo_base)),
                estado='entra', motivo='')
    if prov is not None:
        fila.update(prov_status=prov.get('status'), prov_excluida=prov.get('excluded_from_comparisons'),
                    bloque=prov.get('block'), ronda=prov.get('round'), semilla=prov.get('seed'),
                    retry_of=prov.get('retry_of'), replaces_rep=prov.get('replaces_rep'))
        estado, motivo = _por_provenance(prov)
        fila.update(estado=estado, motivo=motivo)
    fuera = (fila['estado'], fila['motivo']) if fila['estado'] != 'entra' else None
    outcomes = [o for o in rootshift._jsonl(rootshift.ubicar(d, 'outcomes'))
                if o.get('loop') == 'capability-delivery-loop']

    if fuera is None and not outcomes:
        if prov is not None:
            try:
                fila.update(rootshift.sin_entrega(d), entrego=False)
                nota = f"no entregó: éxito 0, sin eficiencia (gastó USD {_num(fila['gasto_usd'], 2, signo=False)})"
                fila['motivo'] = '; '.join(x for x in (fila['motivo'], nota) if x)
            except Exception as e:
                fila.update(estado='error', motivo=str(e) if isinstance(e, ValueError) else f'{type(e).__name__}: {e}')
        else:
            fila.update(estado='no corrió', motivo='sin outcome del delivery loop')
    elif outcomes:
        try:
            fila.update(rootshift.corrida(d, eval_a_story))
        except Exception as e:  # el motivo va al informe; la corrida no se descarta en silencio
            if fuera is None:
                fila.update(estado='error', motivo=f'{type(e).__name__}: {e}')
    if fuera is None and fila['estado'] == 'entra' and prov is not None and prov.get('arm') is not None \
            and campo == CAMPO_BRAZO and fila['brazo'] is not None and prov['arm'] != fila['brazo']:
        fila.update(estado='error', motivo=f"brazo {fila['brazo']!r} en run-start.json y {prov['arm']!r} "
                                           'en provenance.json')
    if fuera is not None:
        fila.update(estado=fuera[0], motivo=fuera[1])
        fila.setdefault('tarea', inicio.get('story'))
    return fila, campo


def _fila_banco(d, campo_brazo):
    campo = campo_brazo or CAMPO_BRAZO_BANCO
    fila = dict(formato='banco', brazo=None, base=None, estado='entra', motivo='')
    try:
        meta = json.loads((d / 'corrida.json').read_text(encoding='utf-8'))
        fila['brazo'] = meta.get(campo)
        if not (d / 'evaluacion.json').exists():
            fila.update(estado='no corrió', motivo='sin evaluacion.json', tarea=meta.get('tarea'))
            return fila, campo
        datos, _, _ = claude_code.corrida(d)
    except Exception as e:
        fila.update(estado='error', motivo=f'{type(e).__name__}: {e}')
        return fila, campo
    # En el banco, `version` es la etiqueta (A o B); la configuración es lo que se compara.
    datos.pop('version')
    fila.update(datos, version=datos['configuracion'], run_id=datos['corrida'], corrida=d.name)
    return fila, campo


def leer_corridas(carpetas, campo_brazo=None, campo_base=CAMPO_BASE, excluir=None, eval_a_story=None):
    """Una fila por subcarpeta de corrida, con su formato, su brazo, su estado y, si se pudo leer, sus métricas.

    `campo_brazo` en None usa el de cada formato: `arm` en Rootshift y `version` en el banco.
    """
    carpetas = [Path(c) for c in ([carpetas] if isinstance(carpetas, (str, Path)) else carpetas)]
    excluir = excluir or {}
    filas = []
    for carpeta in carpetas:
        for d in sorted(p for p in carpeta.iterdir() if p.is_dir()):
            if (d / 'corrida.json').exists():
                fila, campo = _fila_banco(d, campo_brazo)
            else:
                fila, campo = _fila_rootshift(d, campo_brazo, campo_base, eval_a_story)
            fila.update(corrida=d.name, carpeta=carpeta.name)
            if fila['estado'] == 'entra' and fila['brazo'] is None:
                fila.update(estado='sin brazo', motivo=f'la corrida no trae el campo {campo!r}')
            elif fila['estado'] == 'entra' and not fila.get('modelo_ok', True):
                detalle = fila.get('subagentes_otro_modelo_detalle') or \
                    f"declarado {fila.get('modelo_declarado') or '?'}"
                fila.update(estado='modelo distinto',
                            motivo=f"vistos {fila.get('modelos_vistos') or 'ninguno'}; {detalle}")
            filas.append(fila)
    if not filas:
        raise ValueError(f"{', '.join(map(str, carpetas))}: no hay subcarpetas de corridas")
    df = pd.DataFrame(filas)
    # Con varias carpetas, el mismo nombre puede repetirse: se le antepone la carpeta.
    repetidos = df.corrida.duplicated(keep=False)
    df.loc[repetidos, 'corrida'] = df.carpeta[repetidos] + '/' + df.corrida[repetidos]
    for nombre, motivo in excluir.items():
        cual = (df.corrida == nombre) | ((df.carpeta + '/' + df.corrida.str.split('/').str[-1]) == nombre)
        if not cual.any():
            raise ValueError(f'--excluir {nombre}: no hay ninguna corrida con ese nombre')
        df.loc[cual, ['estado', 'motivo']] = ['excluida', motivo]
    _contadas_dos_veces(df)
    for c in ['tarea', 'inicio', 'version', 'run_id', 'eval_pin', 'rootshift', 'claude_code', 'experimento',
              'toco_banco'] + list(METRICAS):
        if c not in df:
            df[c] = np.nan
    df['entrego'] = df['entrego'].map(lambda v: v is not False) if 'entrego' in df else True
    return df


# --- Controles -----------------------------------------------------------------------------------------

def _control(nombre, ok, detalle=''):
    return dict(control=nombre, ok=ok, detalle=detalle)


def _uno_por_story(x, col, nombre, falta):
    if x[col].isna().all():
        return _control(nombre, None, falta)
    distintos = x.groupby('tarea')[col].nunique(dropna=False)
    malas = distintos[distintos > 1].index.tolist()
    if malas:
        return _control(nombre, False, 'distinto entre corridas en: ' + ', '.join(malas))
    return _control(nombre, True)


def controles(usadas, a, b, campo_base=CAMPO_BASE):
    x = usadas
    res = []

    versiones = x.groupby('brazo').version.unique()
    varias = [f"{br}: {', '.join(v)}" for br, v in versiones.items() if len(v) > 1]
    res.append(_control('una sola versión por brazo', not varias, '; '.join(varias)))

    if x.formato.nunique() > 1:
        res.append(_control('un solo formato de corridas', False,
                            'se mezclan corridas de Rootshift y del banco'))
    banco = (x.formato == 'banco').all()

    detalle = []
    for col, nombre in [('rootshift', 'Rootshift'), ('claude_code', 'Claude Code')]:
        valores = x.groupby('brazo')[col].unique()
        if x[col].nunique(dropna=False) > 1:
            detalle.append(f"{nombre}: " + '; '.join(f"{br} {', '.join(map(str, v))}" for br, v in valores.items()))
    res.append(_control('mismo entorno en los dos brazos (Rootshift y Claude Code)', not detalle,
                        '; '.join(detalle)))

    if banco:
        no_aplica = 'no aplica al banco: cada tarea fija la app de partida y los tests'
        res.append(_control('mismo pin de evals por story', None, no_aplica))
        res.append(_control('misma base por story', None, no_aplica))
    else:
        res.append(_uno_por_story(x, 'eval_pin', 'mismo pin de evals por story',
                                  'los reportes de la eval no traen el pin'))
        res.append(_uno_por_story(x, 'base', 'misma base por story',
                                  f'el run-start no trae el campo {campo_base!r}'))

    reps = x.groupby(['tarea', 'brazo']).size().unstack('brazo').reindex(columns=[a, b])
    solas = reps.index[reps.isna().any(axis=1)].tolist()
    res.append(_control('cada story tiene corridas de los dos brazos', not solas,
                        ('quedan afuera: ' + ', '.join(solas)) if solas else ''))
    pares = reps.dropna()
    disparejas = [f'{t} ({int(r[a])} contra {int(r[b])})' for t, r in pares.iterrows() if r[a] != r[b]]
    res.append(_control('misma cantidad de reps por brazo en cada story', not disparejas, ', '.join(disparejas)))

    seguidas = []
    for t, g in x[x.tarea.isin(pares.index)].groupby('tarea'):
        ia, ib = g[g.brazo == a].inicio, g[g.brazo == b].inicio
        if ia.max() < ib.min() or ib.max() < ia.min():
            seguidas.append(t)
    res.append(_control('orden intercalado: en ninguna story un brazo corrió entero antes que el otro',
                        not seguidas, ('un brazo entero antes que el otro en: ' + ', '.join(seguidas)) if seguidas else ''))

    sin_costo = x.corrida[x.costo_usd.isna() & x.entrego].tolist()
    res.append(_control('todas las corridas tienen costo', not sin_costo, ', '.join(sin_costo)))
    if not banco:
        pararon = x[~x.entrego].groupby(['brazo', 'tarea']).size()
        res.append(_control('todas las corridas entregaron', pararon.empty,
                            '; '.join(f'{br} no entregó {n} en {t}' for (br, t), n in pararon.items())))

    if banco:
        experimentos = x.groupby('brazo').experimento.unique()
        res.append(_control('todas las corridas son del mismo experimento', x.experimento.nunique() == 1,
                            '' if x.experimento.nunique() == 1 else
                            '; '.join(f"{br}: {', '.join(map(str, v))}" for br, v in experimentos.items())))
        tocaron = x.corrida[x.toco_banco.map(lambda v: isinstance(v, (bool, np.bool_)) and bool(v))].tolist()
        res.append(_control('ninguna corrida tocó el banco', not tocaron, ', '.join(tocaron)))
    return res


# --- Comparación ---------------------------------------------------------------------------------------

# Todos los facts describen lo medido en las corridas. Ninguno interpreta por qué cambió algo.
ESTATUS = 'observación'


def _commit():
    try:
        raiz = Path(__file__).resolve().parent
        h = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=raiz, capture_output=True, text=True,
                           check=True).stdout.strip()
        sucio = subprocess.run(['git', 'status', '--porcelain', '--', '.'], cwd=raiz, capture_output=True,
                               text=True, check=True).stdout.strip()
        return h + ('-sucio' if sucio else '')
    except Exception:
        return None


def _cambio(f, v):
    """El efecto en la unidad del texto: % para las métricas en log, puntos para el éxito."""
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    return (math.exp(v) - 1) * 100 if f['tipo'] == 'log' else v * 100


def comparar(corridas, a, b, campo_base=CAMPO_BASE, carpeta=None):
    """Resultado de comparar el brazo b contra el a: controles, corridas, facts y veredicto."""
    corridas = corridas.copy()
    # Las de brazo desconocido también: podrían ser de esta comparación.
    propias = corridas[corridas.brazo.isin([a, b]) | corridas.brazo.isna()]
    usadas = propias[(propias.estado == 'entra')].copy()
    bloqueos = [f"{r.corrida}: {r.estado} ({r.motivo})" for r in propias.itertuples() if r.estado in BLOQUEAN]
    for br in (a, b):
        if not (usadas.brazo == br).any():
            bloqueos.append(f'el brazo {br!r} no tiene corridas que entren')

    res = dict(
        a=a, b=b, carpeta=(', '.join(map(str, carpeta)) if isinstance(carpeta, (list, tuple)) else str(carpeta))
        if carpeta else None, formato=sorted(corridas.formato.dropna().unique()),
        fecha=datetime.now(timezone.utc).isoformat(timespec='seconds'),
        generador_commit=_commit(),
        parametros=dict(alfa=generador.ALFA, margen_eficiencia_pct=10, margen_exito_puntos=5,
                        ic='95 % para la diferencia; 90 % para equivalencia y no inferioridad',
                        test='t pareado por story, Benjamini-Hochberg entre las seis métricas'),
        otros_brazos=sorted(map(str, corridas.brazo[~corridas.brazo.isin([a, b]) & corridas.brazo.notna()].unique())),
        bloqueos=bloqueos, controles=[], versiones={}, sin_entrega=None, facts=[], veredicto=None,
    )
    if not usadas.empty:
        usadas['inicio'] = pd.to_datetime(usadas.inicio)
        usadas = usadas.sort_values('inicio')
        usadas['repeticion'] = usadas.groupby(['brazo', 'tarea']).cumcount() + 1
        res['controles'] = controles(usadas, a, b, campo_base)
        res['versiones'] = {br: sorted(usadas.version[usadas.brazo == br].unique()) for br in (a, b)}
        propias = propias.drop(columns='repeticion', errors='ignore').merge(
            usadas[['corrida', 'repeticion']], on='corrida', how='left')
    res['corridas'] = [
        dict(corrida=r.corrida, run_id=getattr(r, 'run_id', None), brazo=r.brazo, tarea=r.tarea,
             repeticion=getattr(r, 'repeticion', None), estado=r.estado, motivo=r.motivo, entrego=r.entrego,
             **{m: getattr(r, m) for m in METRICAS})
        for r in propias.sort_values(['brazo', 'tarea', 'corrida'], na_position='last').itertuples()]
    if bloqueos:
        return res

    pareadas = usadas.groupby('tarea').brazo.nunique()
    usadas = usadas[usadas.tarea.isin(pareadas.index[pareadas == 2])]
    if usadas.empty:
        res['bloqueos'].append('ninguna story tiene corridas de los dos brazos')
        return res
    if not usadas.entrego.all():
        entregas = usadas[usadas.entrego].groupby(['tarea', 'brazo']).size().unstack('brazo')
        ambas = entregas.reindex(columns=[a, b]).dropna().index
        res['sin_entrega'] = dict(
            por_brazo={br: int((~usadas.entrego & (usadas.brazo == br)).sum()) for br in (a, b)},
            corridas_por_brazo={br: int((usadas.brazo == br).sum()) for br in (a, b)},
            stories_sin_eficiencia=sorted(set(usadas.tarea) - set(ambas)))
    df = usadas.assign(version=usadas.brazo)[COLUMNAS]
    facts = generador.comparar(df, a, b)
    v = generador.veredicto(facts, a, b)
    for f in facts.to_dict('records'):
        con_dato = usadas[usadas[f['metrica']].notna()]
        # Sin variación (todas resueltas o ninguna) no hay intervalo: el 0 a 0 no es una medición.
        sin_variacion = not math.isnan(f['valor_unico'])
        legible = (lambda v: None) if sin_variacion else (lambda v: _cambio(f, v))
        res['facts'].append(dict(
            metrica=f['metrica'], nombre=NOMBRE_METRICA[f['metrica']], tipo=f['tipo'], estado=f['estado'],
            estatus_epistemico=ESTATUS,
            n_tareas=f['n_tareas'], efecto=f['efecto'], ic_inf=f['ic_inf'], ic_sup=f['ic_sup'],
            ic90_inf=f['ic90_inf'], ic90_sup=f['ic90_sup'], p=f['p'], q=f['q'],
            unidad='%' if f['tipo'] == 'log' else 'puntos', sin_variacion=sin_variacion,
            cambio=legible(f['efecto']), cambio_ic_inf=legible(f['ic_inf']),
            cambio_ic_sup=legible(f['ic_sup']), texto=f['texto'],
            run_ids={br: sorted(con_dato.run_id[con_dato.brazo == br]) for br in (a, b)},
        ))
    res['veredicto'] = dict(v, afirma={m: x for m, x in v['afirma'].items()})
    return res


# --- Salidas -------------------------------------------------------------------------------------------

def _limpio(x):
    """Lo deja listo para JSON: sin NaN, sin tipos de numpy ni de pandas."""
    if isinstance(x, dict):
        return {str(k): _limpio(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_limpio(v) for v in x]
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        return None if math.isnan(x) else float(x)
    if isinstance(x, pd.Timestamp):
        return x.isoformat()
    if x is pd.NaT:
        return None
    return x


def a_json(res):
    return json.dumps(_limpio(res), ensure_ascii=False, indent=2) + '\n'


def _num(v, decimales=1, signo=True):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return '–'
    return f'{v:{"+" if signo else ""}.{decimales}f}'.replace('.', ',')


def _ok(c):
    if c['ok'] is None and c['detalle'].startswith('no aplica'):
        return 'no aplica'
    return {True: 'ok', False: '**NO**', None: 'sin dato'}[c['ok']]


def _tabla(encabezado, filas):
    lineas = ['| ' + ' | '.join(encabezado) + ' |', '|' + '---|' * len(encabezado)]
    lineas += ['| ' + ' | '.join(str(c).replace('|', '\\|') for c in f) + ' |' for f in filas]
    return lineas


def a_markdown(res):
    a, b = res['a'], res['b']
    l = [f'# Comparación: {a} contra {b}', '']
    l += [f"Generado el {res['fecha']} con el generador en `{res['generador_commit'] or 'sin commit'}`"
          + (f" a partir de `{res['carpeta']}`." if res['carpeta'] else '.'), '']
    if res['versiones']:
        l += [f"- **{br}**: {', '.join(v)}" for br, v in res['versiones'].items()] + ['']

    if res['bloqueos']:
        l += ['## No se comparó', '',
              'Hay corridas que no se pueden usar tal cual. Arreglá el dato o excluí la corrida con '
              '`--excluir corrida=motivo`:', '']
        l += [f'- {x}' for x in res['bloqueos']] + ['']
    else:
        v = res['veredicto']
        l += ['## Resultado', '', f"- **Eficiencia ({v['veredicto']}).** {v['texto']}",
              f"- **Éxito ({v['guarda']}).** {v['texto_guarda']}"]
        if res['sin_entrega']:
            s = res['sin_entrega']
            cuantas = ' y '.join(f"{s['por_brazo'][br]} de {s['corridas_por_brazo'][br]} en {br}" for br in (a, b))
            afuera = s['stories_sin_eficiencia']
            l += [f'- **Ojo: hubo corridas que terminaron sin entregar** ({cuantas}). Cuentan con éxito 0, y la '
                  'eficiencia se calcula solo sobre las entregadas'
                  + (f", así que no incluye estas stories: {', '.join(afuera)}" if afuera else '') + '.']
        l += ['', '## Facts', '']
        l += [f"- {f['texto']}" for f in res['facts']] + ['']
        l += _tabla(['Métrica', 'Estado', 'Cambio', 'IC 95 %', 'q', 'Tareas'],
                    [[f['nombre'], 'sin variación' if f['sin_variacion'] else f['estado'],
                      '–' if f['sin_variacion'] else f"{_num(f['cambio'])} {f['unidad']}",
                      '–' if f['sin_variacion'] else f"{_num(f['cambio_ic_inf'])} a {_num(f['cambio_ic_sup'])}",
                      _num(f['q'], 3, signo=False), f['n_tareas']] for f in res['facts']]) + ['']

    if res['controles']:
        l += ['## Controles', '']
        l += _tabla(['Control', 'Resultado', 'Detalle'],
                    [[c['control'], _ok(c), c['detalle']] for c in res['controles']]) + ['']

    l += ['## Corridas', '']
    l += _tabla(['Corrida', 'Brazo', 'Story', 'Rep', 'Estado', 'Éxito', 'Costo (USD)', 'Duración (s)', 'Motivo'],
                [[c['corrida'], c['brazo'] or '–', c['tarea'] if isinstance(c['tarea'], str) else '–',
                  '–' if c['repeticion'] is None or (isinstance(c['repeticion'], float) and math.isnan(c['repeticion']))
                  else int(c['repeticion']),
                  c['estado'], _num(c['exito'], 0, signo=False), _num(c['costo_usd'], 2, signo=False),
                  _num(c['duracion_s'], 0, signo=False), c['motivo']] for c in res['corridas']]) + ['']
    if res['otros_brazos']:
        l += [f"Corridas de otros brazos, que no entran en esta comparación: {', '.join(res['otros_brazos'])}.", '']

    p = res['parametros']
    l += ['## Método', '',
          f"{p['test'][0].upper() + p['test'][1:]}, con alfa {_num(p['alfa'], 2, signo=False)}. "
          f"IC {p['ic']}. Márgenes de equivalencia: ±{p['margen_eficiencia_pct']} % en las métricas de "
          f"eficiencia y ±{p['margen_exito_puntos']} puntos en el éxito. El veredicto de eficiencia combina "
          'costo, tokens, pasos y duración; el éxito se informa aparte, como guarda. Todos los facts son '
          'observaciones: describen lo que se midió en estas corridas y no explican la causa.', '']
    return '\n'.join(l)


def _slug(x):
    return re.sub(r'[^\w-]+', '_', x)


def _pares(lista):
    return dict(x.split('=', 1) for x in lista or [])


def salida_por_defecto(carpetas):
    return COMPARACIONES / '+'.join(_slug(Path(c).resolve().name) for c in carpetas)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('carpeta', type=Path, nargs='+')
    ap.add_argument('--a', required=True, help='brazo de referencia')
    ap.add_argument('--b', required=True, action='append', help='brazo a comparar (se puede repetir)')
    ap.add_argument('--salida', type=Path, help='carpeta de los informes (por defecto, resultados/comparaciones/<carpeta>)')
    ap.add_argument('--campo-brazo', help='por defecto, arm en Rootshift y version en el banco')
    ap.add_argument('--campo-base', default=CAMPO_BASE)
    ap.add_argument('--excluir', action='append', metavar='CORRIDA=MOTIVO')
    ap.add_argument('--eval-a-story', action='append', metavar='EVAL=STORY')
    args = ap.parse_args(argv)

    corridas = leer_corridas(args.carpeta, args.campo_brazo, args.campo_base,
                             _pares(args.excluir), _pares(args.eval_a_story))
    salida = args.salida or salida_por_defecto(args.carpeta)
    salida.mkdir(parents=True, exist_ok=True)
    bloqueado = False
    for b in args.b:
        res = comparar(corridas, args.a, b, args.campo_base, args.carpeta)
        nombre = f'informe_{_slug(args.a)}_vs_{_slug(b)}'
        (salida / f'{nombre}.md').write_text(a_markdown(res), encoding='utf-8')
        (salida / f'{nombre}.json').write_text(a_json(res), encoding='utf-8')
        estado = 'NO SE COMPARÓ' if res['bloqueos'] else res['veredicto']['veredicto']
        print(f'{args.a} contra {b}: {estado} -> {salida / nombre}.md')
        bloqueado |= bool(res['bloqueos'])
    return 2 if bloqueado else 0


if __name__ == '__main__':
    sys.exit(main())
