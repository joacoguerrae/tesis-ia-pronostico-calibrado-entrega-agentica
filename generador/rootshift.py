"""Adaptador de las corridas de Rootshift al formato común.

Una corrida es la entrega de una story de punta a punta: el capability-delivery-loop, con su build,
su revisión, su QA, la eval ejecutable y el merge. Cada corrida es una carpeta con lo que deja
Rootshift:

- `telemetry.jsonl` y `outcomes.jsonl`: el ledger de esa corrida;
- `eval-reports/index.jsonl`: una línea por cada vez que se corrió la eval (lo escribe run-eval.mjs);
- la eval independiente (opcional): la eval corrida aparte sobre el `main` final;
- `claude-session.stream.jsonl` (opcional): la salida de `claude -p`, de donde sale el costo.

Hay dos disposiciones de carpeta, y cada archivo se busca en las dos (gana la del experimento):
- la del piloto: el ledger en la raíz y la eval independiente en `eval-post-run-independiente/`;
- la del experimento (harness v5.2): el ledger en `ledger/` y la eval independiente en `post-eval/`.
Además, el harness v5.2 deja `run-start.json` (con el brazo), `provenance.json` (si la corrida cuenta),
`cost.json` y `checks.json`. Del `provenance.json` no se usa el campo `tokens`: cuenta solo al
orquestador, sin los subagentes.

Cómo se arma cada columna:

- version: modelo, effort y commit del método, tal como los anota el `run-start`. Rootshift no tiene una
  etiqueta de versión, así que la versión es la combinación de lo que cambia entre configuraciones.
- tarea: el `target` del outcome. Si el target no es una story (pasó en un piloto, donde quedó el id
  de la capability), se toma la story de la eval que se corrió, con el diccionario `eval_a_story`.
- repeticion: el orden de la corrida dentro de su versión y tarea, por hora de inicio.
- exito: 1 si el outcome es `done` y la eval quedó en `pass`, sin archivos modificados y sin tocar las
  evals. Se usa la medición independiente sobre el `main` final si está; si no, la última eval del loop,
  que puede haber corrido en la rama de la story antes del merge. También quedan los escenarios. La
  medición independiente del experimento corre la eval de la story y las de regresión: tienen que pasar
  todas, y los escenarios son los de la story.
- tokens y pasos: de la fila `effort` con `scope: session`. Esa fila ya incluye a los subagentes: sus
  tokens coinciden con el `modelUsage` de Claude Code y sus mensajes con los del agente principal más los
  subagentes. Las filas con `scope: agent` son el detalle por subagente y no se suman, porque se
  contarían dos veces. Los tokens de entrada incluyen los leídos y escritos en caché, como en DeepSWE.
- costo_usd: el `total_cost_usd` del último resultado de Claude Code, que es acumulado. Rootshift no
  guarda costo; sin el stream se usa el `total_cost_usd` de `cost.json`, y sin ninguno de los dos queda
  vacío.
- duracion_s: del `started` al `ts` del outcome, es decir, el reloj del loop. No usa `active_ms`, que
  descuenta las esperas a los revisores, porque esas esperas también son parte de lo que tarda entregar.

Control del modelo: la versión declara un modelo (`claude_code_model` del `run-start`), pero eso no
garantiza que los subagentes lo usen. Cada fila `effort` trae `models`, la lista de modelos que usó ese
agente. Si algún subagente (o la sesión) usó otro modelo, o la fila no trae `models`, la corrida queda
marcada con `modelo_ok = False` y `cargar` avisa. No se descarta: decidir si entra o no es una decisión
del análisis, y tiene que quedar a la vista. Un modelo con sufijo de fecha (`claude-haiku-5-5-2026...`)
cuenta como el mismo modelo.
"""
import json
import re
import warnings
from pathlib import Path

import pandas as pd

from formato import COLUMNAS, validar

STORY = re.compile(r'^\d+-us-')


def _jsonl(ruta):
    if not ruta.exists():
        return []
    return [json.loads(l) for l in ruta.read_text(encoding='utf-8').splitlines() if l.strip()]


# Dónde puede estar cada archivo, en orden: primero la disposición del experimento, después la del piloto.
UBICACIONES = {
    'telemetria': ['ledger/telemetry.jsonl', 'telemetry.jsonl'],
    'outcomes': ['ledger/outcomes.jsonl', 'outcomes.jsonl'],
    'independiente': ['post-eval/index.jsonl', 'eval-post-run-independiente/index.jsonl'],
}


def ubicar(carpeta, archivo):
    """La ruta del archivo en la carpeta de la corrida, en la primera ubicación donde exista.

    Si no está en ninguna, devuelve la primera, que no existe: `_jsonl` la lee como vacía.
    """
    opciones = [Path(carpeta) / o for o in UBICACIONES[archivo]]
    return next((o for o in opciones if o.exists()), opciones[0])


def _segundos(desde, hasta):
    return (pd.Timestamp(hasta) - pd.Timestamp(desde)).total_seconds()


def _costo(carpeta):
    resultados = [e for e in _jsonl(carpeta / 'claude-session.stream.jsonl') if e.get('type') == 'result']
    if resultados:
        return float(resultados[-1]['total_cost_usd'])
    costo = carpeta / 'cost.json'
    if costo.exists():
        return float(json.loads(costo.read_text(encoding='utf-8'))['total_cost_usd'])
    return float('nan')


def _es_modelo(visto, declarado):
    return visto == declarado or visto.startswith(declarado + '-')


def _control_modelo(declarado, sesion, agentes):
    """Qué modelos aparecen en las filas effort y si alguno no es el declarado.

    Una fila sin `models` cuenta como desconocida, no como correcta: no hay forma de saber qué usó.
    """
    def ajenos(filas):
        return [f for f in filas if not f.get('models') or
                any(not _es_modelo(m, declarado) for m in f['models'])]

    vistos = sorted({m for f in [sesion, *agentes] for m in (f.get('models') or [])})
    agentes_ajenos = ajenos(agentes)
    sesion_ajena = bool(ajenos([sesion]))
    return dict(
        modelos_vistos=','.join(vistos),
        subagentes_otro_modelo=len(agentes_ajenos),
        subagentes_otro_modelo_detalle=';'.join(
            f"{a.get('agent', '?')}={','.join(a.get('models') or ['sin-models'])}" for a in agentes_ajenos),
        sesion_otro_modelo=sesion_ajena,
        modelo_ok=not agentes_ajenos and not sesion_ajena,
    )


def _tarea(outcome, evals, eval_a_story):
    if STORY.match(outcome['target']):
        return outcome['target'], False
    nombres = {e['eval'] for e in evals}
    stories = {eval_a_story[n] for n in nombres if n in eval_a_story}
    if len(stories) != 1:
        raise ValueError(f"El target {outcome['target']!r} no es una story y las evals {sorted(nombres)} "
                         'no alcanzan para saber cuál fue: pasá eval_a_story')
    return stories.pop(), True


def _eval_final(carpeta, evals):
    """La medición independiente: si pasaron todas las evals, y la fila de la eval de la story.

    `post-eval/index.jsonl` trae una fila por eval (la de la story y las de regresión). De cada eval vale la
    última vez que corrió. Sin medición independiente se usa la última eval del loop.
    """
    independiente = _jsonl(ubicar(carpeta, 'independiente'))
    por_eval = {e.get('eval'): e for e in independiente} or {None: (evals or [{}])[-1]}
    pasa = all(e.get('verdict') == 'pass' and not e.get('dirty') and e.get('tamper_ok', True)
               for e in por_eval.values())
    archivo = carpeta / 'run-start.json'
    de_la_story = json.loads(archivo.read_text(encoding='utf-8')).get('eval') if archivo.exists() else None
    return pasa, por_eval.get(de_la_story, list(por_eval.values())[-1]), bool(independiente)


def sin_entrega(carpeta):
    """La fila de una corrida que terminó sin cerrar la entrega: éxito 0 y sin métricas de eficiencia.

    Su costo y su duración son los de haber parado, no los de entregar: van aparte, en `gasto_usd`. Pide
    pruebas de que la sesión terminó sola y de que se midió el resultado; si faltan, puede ser una corrida
    cortada o una carpeta incompleta, y es un error.
    """
    carpeta = Path(carpeta)
    telemetria = _jsonl(ubicar(carpeta, 'telemetria'))
    resultados = [e for e in _jsonl(carpeta / 'claude-session.stream.jsonl') if e.get('type') == 'result']
    sesion = [e for e in telemetria if e['kind'] == 'effort' and e.get('scope') == 'session']
    faltan = [que for que, esta in [
        ('el resultado final de la sesión', resultados and not resultados[-1].get('is_error')),
        ('la fila effort de sesión', len(sesion) == 1),
        ('la eval independiente', ubicar(carpeta, 'independiente').exists())] if not esta]
    if faltan:
        raise ValueError(f"no hay outcome del delivery loop y falta {', '.join(faltan)}")
    sesion = sesion[0]
    agentes = [e for e in telemetria if e['kind'] == 'effort' and e.get('scope') == 'agent']
    arranque = json.loads((carpeta / 'run-start.json').read_text(encoding='utf-8'))
    _, eval_story, _ = _eval_final(carpeta, [])
    return dict(
        version=f"{sesion['claude_code_model']}/{sesion['claude_code_effort']}/{sesion['method_commit']}",
        tarea=arranque['story'],
        exito=0.0,
        **dict.fromkeys(['costo_usd', 'tokens_entrada', 'tokens_salida', 'pasos', 'duracion_s'], float('nan')),
        gasto_usd=_costo(carpeta),
        corrida=carpeta.name,
        run_id=sesion.get('run_id') or carpeta.name,
        inicio=pd.Timestamp(arranque['at']),
        escenarios_pasados=eval_story.get('passed'),
        escenarios=eval_story.get('total'),
        eval=eval_story.get('eval'),
        eval_pin=eval_story.get('pin'),
        eval_independiente=True,
        rootshift=sesion.get('rootshift_version'),
        claude_code=sesion.get('claude_code_version'),
        **_control_modelo(sesion['claude_code_model'], sesion, agentes),
    )


def corrida(carpeta, eval_a_story=None):
    """Una fila por carpeta de corrida, con las columnas del formato y las de control."""
    carpeta = Path(carpeta)
    telemetria = _jsonl(ubicar(carpeta, 'telemetria'))
    outcomes = [o for o in _jsonl(ubicar(carpeta, 'outcomes')) if o.get('loop') == 'capability-delivery-loop']
    if len(outcomes) != 1:
        raise ValueError(f'{carpeta.name}: se esperaba un outcome del delivery loop y hay {len(outcomes)}')
    outcome = outcomes[0]
    inicio = next(e for e in telemetria if e['kind'] == 'run-start')
    sesion = [e for e in telemetria if e['kind'] == 'effort' and e.get('scope') == 'session']
    if len(sesion) != 1:
        raise ValueError(f'{carpeta.name}: se esperaba una fila effort de sesión y hay {len(sesion)}')
    sesion = sesion[0]
    agentes = [e for e in telemetria if e['kind'] == 'effort' and e.get('scope') == 'agent']
    evals = _jsonl(carpeta / 'eval-reports' / 'index.jsonl')
    eval_ok, ultima, independiente = _eval_final(carpeta, evals)
    tarea, tarea_por_eval = _tarea(outcome, evals, eval_a_story or {})

    return dict(
        version=f"{inicio['claude_code_model']}/{inicio['claude_code_effort']}/{inicio['method_commit']}",
        tarea=tarea,
        exito=float(outcome['outcome'] == 'done' and eval_ok),
        costo_usd=_costo(carpeta),
        tokens_entrada=float(sesion['tokens_in'] + sesion['tokens_cache_read'] + sesion['tokens_cache_write']),
        tokens_salida=float(sesion['tokens_out']),
        pasos=float(sesion['messages']),
        duracion_s=_segundos(outcome['started'], outcome['ts']),
        # Control y contexto: no entran en los facts, sirven para rastrear y auditar cada corrida.
        corrida=carpeta.name,
        run_id=outcome['run_id'],
        inicio=pd.Timestamp(outcome['started']),
        outcome=outcome['outcome'],
        escenarios_pasados=ultima.get('passed'),
        escenarios=ultima.get('total'),
        evals_corridas=len(evals),
        eval=ultima.get('eval'),
        eval_pin=ultima.get('pin'),
        eval_commit=ultima.get('app_commit'),
        eval_rama=ultima.get('app_branch'),
        eval_independiente=independiente,
        disposicion='experimento' if (carpeta / 'ledger').is_dir() else 'piloto',
        rebotes=outcome.get('bounces'),
        rondas_de_revision=max((a.get('review_round') or 0 for a in agentes), default=0),
        subagentes=len(agentes),
        mensajes_subagentes=sum(a['messages'] for a in agentes),
        activo_s=outcome.get('active_ms', float('nan')) / 1000,
        espera_s=outcome.get('waiting_ms', float('nan')) / 1000,
        tarea_por_eval=tarea_por_eval,
        rootshift=inicio.get('rootshift_version'),
        claude_code=inicio.get('claude_code_version'),
        **_control_modelo(inicio['claude_code_model'], sesion, agentes),
    )


def cargar(carpeta, eval_a_story=None):
    """Todas las corridas de una carpeta (una subcarpeta por corrida) en el formato común."""
    filas = [corrida(d, eval_a_story) for d in sorted(Path(carpeta).iterdir())
             if d.is_dir() and ubicar(d, 'outcomes').exists()]
    df = pd.DataFrame(filas).sort_values('inicio')
    df.insert(2, 'repeticion', df.groupby(['version', 'tarea']).cumcount() + 1)
    df = df.reset_index(drop=True)
    validar(df[COLUMNAS])
    marcadas = df[~df.modelo_ok]
    if len(marcadas):
        detalle = '; '.join(f'{r.corrida} ({r.version}: vistos {r.modelos_vistos or "ninguno"})'
                            for r in marcadas.itertuples())
        warnings.warn(f'{len(marcadas)} corrida(s) usaron un modelo distinto del declarado: {detalle}',
                      stacklevel=2)
    return df
