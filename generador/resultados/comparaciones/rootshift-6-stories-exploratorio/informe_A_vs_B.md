# Comparación: A contra B

Generado el 2026-12-19T11:40:42+00:00 con el generador en `0c98d34` a partir de `b1runs, b2runs, b3runs, e2b4, e2b5, e2b6`.

- **A**: claude-sonnet-5-5/medium/239201ec
- **B**: claude-haiku-5-5/medium/239201ec

## Resultado

- **Eficiencia (trade-off).** Trade-off de eficiencia entre A y B: B mejora en el costo, pero empeora en los tokens de entrada, los tokens de salida, los pasos y la duración (6 tareas).
- **Éxito (incierto).** Guarda del éxito, de A a B: no se puede descartar un cambio de más de 5 puntos en la tasa de éxito (IC 90 %: de -16,8 a +5,6 puntos).
- **Ojo: hubo corridas que terminaron sin entregar** (0 de 18 en A y 1 de 18 en B). Cuentan con éxito 0, y la eficiencia se calcula solo sobre las entregadas.

## Facts

- No se puede concluir si la tasa de éxito cambia de A a B (IC 95 %: de -19,8 a +8,7 puntos; 6 tareas).
- De A a B, el costo baja 70 % (IC 95 %: de -79 a -59 %; 6 tareas).
- De A a B, los tokens de entrada suben 173 % (IC 95 %: de +117 a +244 %; 6 tareas).
- De A a B, los tokens de salida suben 324 % (IC 95 %: de +230 a +444 %; 6 tareas).
- De A a B, los pasos suben 86 % (IC 95 %: de +55 a +124 %; 6 tareas).
- De A a B, la duración sube 140 % (IC 95 %: de +78 a +223 %; 6 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | no concluyente | -5,6 puntos | -19,8 a +8,7 | 0,363 | 6 |
| el costo | diferencia | -70,3 % | -78,6 a -58,6 | 0,000 | 6 |
| los tokens de entrada | diferencia | +173,2 % | +116,9 a +244,1 | 0,000 | 6 |
| los tokens de salida | diferencia | +323,6 % | +230,0 a +443,8 | 0,000 | 6 |
| los pasos | diferencia | +86,3 % | +54,9 a +124,2 | 0,001 | 6 |
| la duración | diferencia | +140,0 % | +78,3 a +223,2 | 0,001 | 6 |

## Controles

| Control | Resultado | Detalle |
|---|---|---|
| una sola versión por brazo | ok |  |
| mismo entorno en los dos brazos (Rootshift y Claude Code) | ok |  |
| mismo pin de evals por story | ok |  |
| misma base por story | ok |  |
| cada story tiene corridas de los dos brazos | ok |  |
| misma cantidad de reps por brazo en cada story | ok |  |
| orden intercalado: en ninguna story un brazo corrió entero antes que el otro | ok |  |
| todas las corridas tienen costo | ok |  |
| todas las corridas entregaron | **NO** | B no entregó 1 en 03-us-checkin |

## Corridas

| Corrida | Brazo | Story | Rep | Estado | Éxito | Costo (USD) | Duración (s) | Motivo |
|---|---|---|---|---|---|---|---|---|
| exp2-b6-admin-A-r1 | A | 03-us-admin-gestionar-salas | 1 | entra | 1 | 0,67 | 123 |  |
| exp2-b6-admin-A-r2 | A | 03-us-admin-gestionar-salas | 2 | entra | 1 | 1,14 | 193 |  |
| exp2-b6-admin-A-r3 | A | 03-us-admin-gestionar-salas | 3 | entra | 1 | 0,89 | 224 |  |
| exp2-b5-checkin-A-r1 | A | 03-us-checkin | 1 | entra | 1 | 0,93 | 198 |  |
| exp2-b5-checkin-A-r2 | A | 03-us-checkin | 2 | entra | 1 | 0,75 | 127 |  |
| exp2-b5-checkin-A-r3 | A | 03-us-checkin | 3 | entra | 1 | 0,80 | 111 |  |
| exp-b2-filtrar-A-r1 | A | 03-us-filtrar-salas | 1 | entra | 1 | 0,62 | 101 |  |
| exp-b2-filtrar-A-r2 | A | 03-us-filtrar-salas | 2 | entra | 1 | 1,01 | 129 |  |
| exp-b2-filtrar-A-r3 | A | 03-us-filtrar-salas | 3 | entra | 1 | 0,71 | 175 |  |
| exp-b3-login-A-r1 | A | 03-us-login-logout | 1 | entra | 1 | 1,98 | 457 |  |
| exp-b3-login-A-r2 | A | 03-us-login-logout | 2 | entra | 1 | 1,81 | 328 |  |
| exp-b3-login-A-r3 | A | 03-us-login-logout | 3 | entra | 1 | 1,47 | 229 |  |
| exp-b1-registro-A-r1 | A | 03-us-registro | 1 | entra | 1 | 1,09 | 178 |  |
| exp-b1-registro-A-r2 | A | 03-us-registro | 2 | entra | 1 | 0,90 | 190 |  |
| exp-b1-registro-A-r3 | A | 03-us-registro | 3 | entra | 1 | 1,08 | 221 |  |
| exp2-b4-reservar-A-r1 | A | 03-us-reservar-franja | 1 | entra | 1 | 1,41 | 273 |  |
| exp2-b4-reservar-A-r2 | A | 03-us-reservar-franja | 2 | entra | 1 | 1,49 | 319 |  |
| exp2-b4-reservar-A-r3 | A | 03-us-reservar-franja | 3 | entra | 1 | 0,90 | 185 |  |
| exp2-b6-admin-B-r1 | B | 03-us-admin-gestionar-salas | 1 | entra | 1 | 0,18 | 400 |  |
| exp2-b6-admin-B-r2 | B | 03-us-admin-gestionar-salas | 2 | entra | 1 | 0,18 | 369 |  |
| exp2-b6-admin-B-r3 | B | 03-us-admin-gestionar-salas | 3 | entra | 1 | 0,20 | 415 |  |
| exp2-b5-checkin-B-r1 | B | 03-us-checkin | 1 | entra | 1 | 0,37 | 373 |  |
| exp2-b5-checkin-B-r2 | B | 03-us-checkin | 2 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,21) |
| exp2-b5-checkin-B-r3 | B | 03-us-checkin | 3 | entra | 1 | 0,18 | 530 |  |
| exp-b2-filtrar-B-r1 | B | 03-us-filtrar-salas | 1 | entra | 1 | 0,49 | 585 |  |
| exp-b2-filtrar-B-r2 | B | 03-us-filtrar-salas | 2 | entra | 1 | 0,52 | 662 |  |
| exp-b2-filtrar-B-r3 | B | 03-us-filtrar-salas | – | fuera por el harness | – | – | – | provenance: excluded_from_comparisons (background shell aborted mid-session at ~300s (exit_code unknown; infra failure, not quota)) |
| exp-b2-filtrar-B-r3-retry1 | B | 03-us-filtrar-salas | 3 | entra | 1 | 0,19 | 250 | reemplaza a exp-b2-filtrar-B-r3 |
| exp-b3-login-B-r1 | B | 03-us-login-logout | 1 | entra | 1 | 0,34 | 472 |  |
| exp-b3-login-B-r2 | B | 03-us-login-logout | 2 | entra | 1 | 0,43 | 670 |  |
| exp-b3-login-B-r3 | B | 03-us-login-logout | 3 | entra | 1 | 0,42 | 524 |  |
| exp-b1-registro-B-r1 | B | 03-us-registro | 1 | entra | 1 | 0,30 | 271 |  |
| exp-b1-registro-B-r2 | B | 03-us-registro | 2 | entra | 1 | 0,28 | 419 |  |
| exp-b1-registro-B-r3 | B | 03-us-registro | 3 | entra | 1 | 0,22 | 435 |  |
| exp2-b4-reservar-B-r1 | B | 03-us-reservar-franja | 1 | entra | 1 | 0,50 | 889 |  |
| exp2-b4-reservar-B-r2 | B | 03-us-reservar-franja | 2 | entra | 1 | 0,40 | 589 |  |
| exp2-b4-reservar-B-r3 | B | 03-us-reservar-franja | 3 | entra | 1 | 0,49 | 444 |  |

Corridas de otros brazos, que no entran en esta comparación: Ap.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda.
