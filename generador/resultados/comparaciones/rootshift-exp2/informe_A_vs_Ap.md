# Comparación: A contra Ap

Generado el 2026-12-19T11:40:41+00:00 con el generador en `0c98d34` a partir de `e2b4, e2b5, e2b6`.

- **A**: claude-sonnet-5-5/medium/239201ec
- **Ap**: claude-sonnet-5-5/medium/239201ec

## Resultado

- **Eficiencia (sin conclusión).** Sin conclusión de eficiencia entre A y Ap: no se puede descartar un cambio mayor que el margen en el costo, los tokens de entrada, los tokens de salida, los pasos y la duración (3 tareas).
- **Éxito (sin variación).** Guarda del éxito, de A a Ap: sin variación: todas las corridas de las dos versiones resolvieron su tarea.

## Facts

- No se puede comparar la tasa de éxito de A a Ap: todas las corridas de las dos versiones resolvieron su tarea (3 tareas).
- No se puede concluir si el costo cambia de A a Ap (IC 95 %: de -12 a +33 %; 3 tareas).
- No se puede concluir si los tokens de entrada cambian de A a Ap (IC 95 %: de -9 a +24 %; 3 tareas).
- No se puede concluir si los tokens de salida cambian de A a Ap (IC 95 %: de -17 a +44 %; 3 tareas).
- No se puede concluir si los pasos cambian de A a Ap (IC 95 %: de -7 a +25 %; 3 tareas).
- No se puede concluir si la duración cambia de A a Ap (IC 95 %: de -12 a +55 %; 3 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | sin variación | – | – | 1,000 | 3 |
| el costo | no concluyente | +8,0 % | -12,3 a +32,9 | 0,339 | 3 |
| los tokens de entrada | no concluyente | +5,9 % | -9,3 a +23,6 | 0,339 | 3 |
| los tokens de salida | no concluyente | +9,7 % | -16,5 a +44,1 | 0,339 | 3 |
| los pasos | no concluyente | +7,8 % | -7,4 a +25,5 | 0,339 | 3 |
| la duración | no concluyente | +16,9 % | -11,7 a +54,8 | 0,339 | 3 |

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
| exp2-b6-admin-Ap-r1 | Ap | 03-us-admin-gestionar-salas | 1 | entra | 1 | 0,97 | 182 |  |
| exp2-b6-admin-Ap-r2 | Ap | 03-us-admin-gestionar-salas | 2 | entra | 1 | 0,89 | 189 |  |
| exp2-b6-admin-Ap-r3 | Ap | 03-us-admin-gestionar-salas | 3 | entra | 1 | 0,74 | 167 |  |
| exp2-b5-checkin-Ap-r1 | Ap | 03-us-checkin | 1 | entra | 1 | 1,04 | 157 |  |
| exp2-b5-checkin-Ap-r2 | Ap | 03-us-checkin | 2 | entra | 1 | 0,82 | 162 |  |
| exp2-b5-checkin-Ap-r3 | Ap | 03-us-checkin | 3 | entra | 1 | 0,97 | 217 |  |
| exp2-b4-reservar-Ap-r1 | Ap | 03-us-reservar-franja | 1 | entra | 1 | 1,09 | 202 |  |
| exp2-b4-reservar-Ap-r2 | Ap | 03-us-reservar-franja | 2 | entra | 1 | 1,72 | 440 |  |
| exp2-b4-reservar-Ap-r3 | Ap | 03-us-reservar-franja | 3 | entra | 1 | 1,46 | 349 |  |

Corridas de otros brazos, que no entran en esta comparación: B.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda.
