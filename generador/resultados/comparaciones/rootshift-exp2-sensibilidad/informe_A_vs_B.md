# Comparación: A contra B

Generado el 2026-12-19T11:40:41+00:00 con el generador en `0c98d34` a partir de `sens3`.

- **A**: claude-sonnet-5-5/medium/239201ec
- **B**: claude-haiku-5-5/medium/239201ec

## Resultado

- **Eficiencia (trade-off).** Trade-off de eficiencia entre A y B: B mejora en el costo, pero empeora en los tokens de entrada, los tokens de salida, los pasos y la duración (3 tareas).
- **Éxito (sin variación).** Guarda del éxito, de A a B: sin variación: todas las corridas de las dos versiones resolvieron su tarea.

## Facts

- No se puede comparar la tasa de éxito de A a B: todas las corridas de las dos versiones resolvieron su tarea (3 tareas).
- De A a B, el costo baja 72 % (IC 95 %: de -86 a -43 %; 3 tareas).
- De A a B, los tokens de entrada suben 188 % (IC 95 %: de +110 a +296 %; 3 tareas).
- De A a B, los tokens de salida suben 314 % (IC 95 %: de +247 a +393 %; 3 tareas).
- De A a B, los pasos suben 96 % (IC 95 %: de +57 a +146 %; 3 tareas).
- De A a B, la duración sube 150 % (IC 95 %: de +87 a +235 %; 3 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | sin variación | – | – | 1,000 | 3 |
| el costo | diferencia | -71,6 % | -85,8 a -42,9 | 0,019 | 3 |
| los tokens de entrada | diferencia | +188,1 % | +109,7 a +295,9 | 0,009 | 3 |
| los tokens de salida | diferencia | +313,9 % | +247,2 a +393,5 | 0,005 | 3 |
| los pasos | diferencia | +96,4 % | +56,7 a +146,2 | 0,009 | 3 |
| la duración | diferencia | +150,0 % | +86,6 a +235,0 | 0,009 | 3 |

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
| todas las corridas entregaron | ok |  |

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
| exp2-b5-checkin-B-r2 | B | 03-us-checkin | 2 | entra | 1 | 0,21 | 327 |  |
| exp2-b5-checkin-B-r3 | B | 03-us-checkin | 3 | entra | 1 | 0,18 | 530 |  |
| exp2-b4-reservar-B-r1 | B | 03-us-reservar-franja | 1 | entra | 1 | 0,50 | 889 |  |
| exp2-b4-reservar-B-r2 | B | 03-us-reservar-franja | 2 | entra | 1 | 0,40 | 589 |  |
| exp2-b4-reservar-B-r3 | B | 03-us-reservar-franja | 3 | entra | 1 | 0,49 | 444 |  |

Corridas de otros brazos, que no entran en esta comparación: Ap.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda.
