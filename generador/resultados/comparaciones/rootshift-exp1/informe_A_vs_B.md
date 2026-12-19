# Comparación: A contra B

Generado el 2026-12-19T11:40:42+00:00 con el generador en `0c98d34` a partir de `b1runs, b2runs, b3runs, b4runs, b5runs, b6runs`.

- **A**: claude-sonnet-5-5/medium/239201ec
- **B**: claude-haiku-5-5/medium/239201ec

## Resultado

- **Eficiencia (sin conclusión).** Sin conclusión de eficiencia entre A y B: no se puede descartar un cambio mayor que el margen en el costo, los tokens de entrada, los tokens de salida, los pasos y la duración (3 tareas).
- **Éxito (no mejora).** Guarda del éxito, de A a B: la tasa de éxito no sube más de 5 puntos, pero podría bajar más (IC 90 %: de -95,1 a -4,9 puntos).
- **Ojo: hubo corridas que terminaron sin entregar** (0 de 18 en A y 9 de 18 en B). Cuentan con éxito 0, y la eficiencia se calcula solo sobre las entregadas, así que no incluye estas stories: 03-us-admin-gestionar-salas, 03-us-checkin, 03-us-reservar-franja.

## Facts

- No se puede concluir si la tasa de éxito cambia de A a B (IC 95 %: de -107,5 a +7,5 puntos; 6 tareas).
- No se puede concluir si el costo cambia de A a B (IC 95 %: de -89 a -17 %; 3 tareas).
- No se puede concluir si los tokens de entrada cambian de A a B (IC 95 %: de +22 a +433 %; 3 tareas).
- No se puede concluir si los tokens de salida cambian de A a B (IC 95 %: de +71 a +965 %; 3 tareas).
- No se puede concluir si los pasos cambian de A a B (IC 95 %: de -5 a +223 %; 3 tareas).
- No se puede concluir si la duración cambia de A a B (IC 95 %: de -16 a +489 %; 3 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | no concluyente | -50,0 puntos | -107,5 a +7,5 | 0,076 | 6 |
| el costo | no concluyente | -69,7 % | -88,9 a -17,0 | 0,073 | 3 |
| los tokens de entrada | no concluyente | +154,8 % | +21,8 a +433,2 | 0,073 | 3 |
| los tokens de salida | no concluyente | +326,5 % | +70,7 a +965,4 | 0,073 | 3 |
| los pasos | no concluyente | +75,4 % | -4,6 a +222,5 | 0,076 | 3 |
| la duración | no concluyente | +122,7 % | -15,8 a +489,0 | 0,076 | 3 |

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
| todas las corridas entregaron | **NO** | B no entregó 3 en 03-us-admin-gestionar-salas; B no entregó 3 en 03-us-checkin; B no entregó 3 en 03-us-reservar-franja |

## Corridas

| Corrida | Brazo | Story | Rep | Estado | Éxito | Costo (USD) | Duración (s) | Motivo |
|---|---|---|---|---|---|---|---|---|
| exp-b6-admin-A-r1 | A | 03-us-admin-gestionar-salas | 1 | entra | 1 | 1,15 | 247 |  |
| exp-b6-admin-A-r2 | A | 03-us-admin-gestionar-salas | 2 | entra | 1 | 1,31 | 245 |  |
| exp-b6-admin-A-r3 | A | 03-us-admin-gestionar-salas | 3 | entra | 1 | 1,47 | 282 |  |
| exp-b5-checkin-A-r1 | A | 03-us-checkin | 1 | entra | 1 | 0,79 | 119 |  |
| exp-b5-checkin-A-r2 | A | 03-us-checkin | 2 | entra | 1 | 0,75 | 112 |  |
| exp-b5-checkin-A-r3 | A | 03-us-checkin | 3 | entra | 1 | 1,20 | 1695 |  |
| exp-b2-filtrar-A-r1 | A | 03-us-filtrar-salas | 1 | entra | 1 | 0,62 | 101 |  |
| exp-b2-filtrar-A-r2 | A | 03-us-filtrar-salas | 2 | entra | 1 | 1,01 | 129 |  |
| exp-b2-filtrar-A-r3 | A | 03-us-filtrar-salas | 3 | entra | 1 | 0,71 | 175 |  |
| exp-b3-login-A-r1 | A | 03-us-login-logout | 1 | entra | 1 | 1,98 | 457 |  |
| exp-b3-login-A-r2 | A | 03-us-login-logout | 2 | entra | 1 | 1,81 | 328 |  |
| exp-b3-login-A-r3 | A | 03-us-login-logout | 3 | entra | 1 | 1,47 | 229 |  |
| exp-b1-registro-A-r1 | A | 03-us-registro | 1 | entra | 1 | 1,09 | 178 |  |
| exp-b1-registro-A-r2 | A | 03-us-registro | 2 | entra | 1 | 0,90 | 190 |  |
| exp-b1-registro-A-r3 | A | 03-us-registro | 3 | entra | 1 | 1,08 | 221 |  |
| exp-b4-reservar-A-r1 | A | 03-us-reservar-franja | 1 | entra | 1 | 1,51 | 294 |  |
| exp-b4-reservar-A-r2 | A | 03-us-reservar-franja | 2 | entra | 1 | 1,75 | 391 |  |
| exp-b4-reservar-A-r3 | A | 03-us-reservar-franja | 3 | entra | 1 | 1,19 | 200 |  |
| exp-b6-admin-B-r1 | B | 03-us-admin-gestionar-salas | 1 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,04) |
| exp-b6-admin-B-r2 | B | 03-us-admin-gestionar-salas | 2 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,02) |
| exp-b6-admin-B-r3 | B | 03-us-admin-gestionar-salas | 3 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,03) |
| exp-b5-checkin-B-r1 | B | 03-us-checkin | 1 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,03) |
| exp-b5-checkin-B-r2 | B | 03-us-checkin | 2 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,03) |
| exp-b5-checkin-B-r3 | B | 03-us-checkin | 3 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,03) |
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
| exp-b4-reservar-B-r1 | B | 03-us-reservar-franja | 1 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,04) |
| exp-b4-reservar-B-r2 | B | 03-us-reservar-franja | 2 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,03) |
| exp-b4-reservar-B-r3 | B | 03-us-reservar-franja | 3 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,03) |

Corridas de otros brazos, que no entran en esta comparación: Ap.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda.
