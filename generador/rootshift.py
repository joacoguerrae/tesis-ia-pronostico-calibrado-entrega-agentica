"""Adaptador de las corridas de Rootshift al formato común.

Una corrida es la entrega de una story de punta a punta: el capability-delivery-loop, con su build,
su revisión, su QA, la eval ejecutable y el merge. Cada corrida es una carpeta con lo que deja
Rootshift:

- `telemetry.jsonl` y `outcomes.jsonl`: el ledger de esa corrida;
- `eval-reports/index.jsonl`: una línea por cada vez que se corrió la eval (lo escribe run-eval.mjs);
- `eval-post-run-independiente/index.jsonl` (opcional): la eval corrida aparte sobre el `main` final;
- `claude-session.stream.jsonl` (opcional): la salida de `claude -p`, de donde sale el costo.

Cómo se arma cada columna:

- version: modelo, effort y commit del método, tal como los anota el `run-start`. Rootshift no tiene una
  etiqueta de versión, así que la versión es la combinación de lo que cambia entre configuraciones.
- tarea: el `target` del outcome. Si el target no es una story (pasó en un piloto, donde quedó el id
  de la capability), se toma la story de la eval que se corrió, con el diccionario `eval_a_story`.
- repeticion: el orden de la corrida dentro de su versión y tarea, por hora de inicio.
- exito: 1 si el outcome es `done` y la eval quedó en `pass`, sin archivos modificados y sin tocar las
  evals. Se usa la medición independiente sobre el `main` final si está; si no, la última eval del loop,
  que puede haber corrido en la rama de la story antes del merge. También quedan los escenarios.
- tokens y pasos: de la fila `effort` con `scope: session`. Esa fila ya incluye a los subagentes: sus
  tokens coinciden con el `modelUsage` de Claude Code y sus mensajes con los del agente principal más los
  subagentes. Las filas con `scope: agent` son el detalle por subagente y no se suman, porque se
  contarían dos veces. Los tokens de entrada incluyen los leídos y escritos en caché, como en DeepSWE.
- costo_usd: el `total_cost_usd` del último resultado de Claude Code, que es acumulado. Rootshift no
  guarda costo; sin el stream queda vacío.
- duracion_s: del `started` al `ts` del outcome, es decir, el reloj del loop. No usa `active_ms`, que
  descuenta las esperas a los revisores, porque esas esperas también son parte de lo que tarda entregar.
"""
import json
import re
from pathlib import Path

import pandas as pd

from formato import COLUMNAS, validar

STORY = re.compile(r'^\d+-us-')


def _jsonl(ruta):
    if not ruta.exists():
        return []
    return [json.loads(l) for l in ruta.read_text().splitlines() if l.strip()]


def _segundos(desde, hasta):
    return (pd.Timestamp(hasta) - pd.Timestamp(desde)).total_seconds()


def _costo(carpeta):
    resultados = [e for e in _jsonl(carpeta / 'claude-session.stream.jsonl') if e.get('type') == 'result']
    return float(resultados[-1]['total_cost_usd']) if resultados else float('nan')


def _tarea(outcome, evals, eval_a_story):
    if STORY.match(outcome['target']):
        return outcome['target'], False
    nombres = {e['eval'] for e in evals}
    stories = {eval_a_story[n] for n in nombres if n in eval_a_story}
    if len(stories) != 1:
        raise ValueError(f"El target {outcome['target']!r} no es una story y las evals {sorted(nombres)} "
                         'no alcanzan para saber cuál fue: pasá eval_a_story')
    return stories.pop(), True


def corrida(carpeta, eval_a_story=None):
    """Una fila por carpeta de corrida, con las columnas del formato y las de control."""
    carpeta = Path(carpeta)
    telemetria = _jsonl(carpeta / 'telemetry.jsonl')
    outcomes = [o for o in _jsonl(carpeta / 'outcomes.jsonl') if o.get('loop') == 'capability-delivery-loop']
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
    independiente = _jsonl(carpeta / 'eval-post-run-independiente' / 'index.jsonl')
    ultima = (independiente or evals or [{}])[-1]
    tarea, tarea_por_eval = _tarea(outcome, evals, eval_a_story or {})

    eval_ok = (ultima.get('verdict') == 'pass' and not ultima.get('dirty') and ultima.get('tamper_ok', True))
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
        eval_commit=ultima.get('app_commit'),
        eval_rama=ultima.get('app_branch'),
        eval_independiente=bool(independiente),
        rebotes=outcome.get('bounces'),
        rondas_de_revision=max((a.get('review_round') or 0 for a in agentes), default=0),
        subagentes=len(agentes),
        mensajes_subagentes=sum(a['messages'] for a in agentes),
        activo_s=outcome.get('active_ms', float('nan')) / 1000,
        espera_s=outcome.get('waiting_ms', float('nan')) / 1000,
        tarea_por_eval=tarea_por_eval,
        rootshift=inicio.get('rootshift_version'),
        claude_code=inicio.get('claude_code_version'),
    )


def cargar(carpeta, eval_a_story=None):
    """Todas las corridas de una carpeta (una subcarpeta por corrida) en el formato común."""
    filas = [corrida(d, eval_a_story) for d in sorted(Path(carpeta).iterdir())
             if (d / 'outcomes.jsonl').exists()]
    df = pd.DataFrame(filas).sort_values('inicio')
    df.insert(2, 'repeticion', df.groupby(['version', 'tarea']).cumcount() + 1)
    df = df.reset_index(drop=True)
    validar(df[COLUMNAS])
    return df
