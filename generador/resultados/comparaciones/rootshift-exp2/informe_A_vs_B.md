# Comparación: A contra B

Generado el 2026-12-19T11:40:41+00:00 con el generador en `0c98d34` a partir de `e2b4, e2b5, e2b6`.

- **A**: claude-sonnet-5-5/medium/239201ec
- **B**: claude-haiku-5-5/medium/239201ec

## Resultado

- **Eficiencia (trade-off).** Trade-off de eficiencia entre A y B: B mejora en el costo, pero empeora en los tokens de entrada, los tokens de salida, los pasos y la duración (3 tareas).
- **Éxito (incierto).** Guarda del éxito, de A a B: no se puede descartar un cambio de más de 5 puntos en la tasa de éxito (IC 90 %: de -43,6 a +21,3 puntos).
- **Ojo: hubo corridas que terminaron sin entregar** (0 de 9 en A y 1 de 9 en B). Cuentan con éxito 0, y la eficiencia se calcula solo sobre las entregadas.

## Facts

- No se puede concluir si la tasa de éxito cambia de A a B (IC 95 %: de -58,9 a +36,7 puntos; 3 tareas).
- De A a B, el costo baja 71 % (IC 95 %: de -86 a -40 %; 3 tareas).
- De A a B, los tokens de entrada suben 193 % (IC 95 %: de +110 a +309 %; 3 tareas).
- De A a B, los tokens de salida suben 321 % (IC 95 %: de +250 a +406 %; 3 tareas).
- De A a B, los pasos suben 98 % (IC 95 %: de +61 a +142 %; 3 tareas).
- De A a B, la duración sube 159 % (IC 95 %: de +67 a +300 %; 3 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | no concluyente | -11,1 puntos | -58,9 a +36,7 | 0,423 | 3 |
| el costo | diferencia | -70,8 % | -85,7 a -40,4 | 0,021 | 3 |
| los tokens de entrada | diferencia | +192,9 % | +109,8 a +308,8 | 0,010 | 3 |
| los tokens de salida | diferencia | +320,8 % | +249,6 a +406,5 | 0,005 | 3 |
| los pasos | diferencia | +97,9 % | +61,5 a +142,5 | 0,010 | 3 |
| la duración | diferencia | +158,7 % | +67,4 a +299,7 | 0,017 | 3 |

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
| exp2-b4-reservar-A-r1 | A | 03-us-reservar-franja | 1 | entra | 1 | 1,41 | 273 |  |
| exp2-b4-reservar-A-r2 | A | 03-us-reservar-franja | 2 | entra | 1 | 1,49 | 319 |  |
| exp2-b4-reservar-A-r3 | A | 03-us-reservar-franja | 3 | entra | 1 | 0,90 | 185 |  |
| exp2-b6-admin-B-r1 | B | 03-us-admin-gestionar-salas | 1 | entra | 1 | 0,18 | 400 |  |
| exp2-b6-admin-B-r2 | B | 03-us-admin-gestionar-salas | 2 | entra | 1 | 0,18 | 369 |  |
| exp2-b6-admin-B-r3 | B | 03-us-admin-gestionar-salas | 3 | entra | 1 | 0,20 | 415 |  |
| exp2-b5-checkin-B-r1 | B | 03-us-checkin | 1 | entra | 1 | 0,37 | 373 |  |
| exp2-b5-checkin-B-r2 | B | 03-us-checkin | 2 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,21) |
| exp2-b5-checkin-B-r3 | B | 03-us-checkin | 3 | entra | 1 | 0,18 | 530 |  |
| exp2-b4-reservar-B-r1 | B | 03-us-reservar-franja | 1 | entra | 1 | 0,50 | 889 |  |
| exp2-b4-reservar-B-r2 | B | 03-us-reservar-franja | 2 | entra | 1 | 0,40 | 589 |  |
| exp2-b4-reservar-B-r3 | B | 03-us-reservar-franja | 3 | entra | 1 | 0,49 | 444 |  |

Corridas de otros brazos, que no entran en esta comparación: Ap.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda.
