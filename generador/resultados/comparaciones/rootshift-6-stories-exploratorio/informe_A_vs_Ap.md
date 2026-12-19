# Comparación: A contra Ap

Generado el 2026-12-19T11:40:42+00:00 con el generador en `0c98d34` a partir de `b1runs, b2runs, b3runs, e2b4, e2b5, e2b6`.

- **A**: claude-sonnet-5-5/medium/239201ec
- **Ap**: claude-sonnet-5-5/medium/239201ec

## Resultado

- **Eficiencia (sin conclusión).** Sin conclusión de eficiencia entre A y Ap: no se puede descartar un cambio mayor que el margen en el costo, los tokens de entrada, los tokens de salida y la duración (6 tareas).
- **Éxito (sin variación).** Guarda del éxito, de A a Ap: sin variación: todas las corridas de las dos versiones resolvieron su tarea.

## Facts

- No se puede comparar la tasa de éxito de A a Ap: todas las corridas de las dos versiones resolvieron su tarea (6 tareas).
- No se puede concluir si el costo cambia de A a Ap (IC 95 %: de -7 a +13 %; 6 tareas).
- No se puede concluir si los tokens de entrada cambian de A a Ap (IC 95 %: de -7 a +13 %; 6 tareas).
- No se puede concluir si los tokens de salida cambian de A a Ap (IC 95 %: de -14 a +18 %; 6 tareas).
- Los pasos son equivalentes entre A y Ap: la diferencia queda dentro de ±10 % (IC 90 %: de -7 a +9 %; 6 tareas).
- No se puede concluir si la duración cambia de A a Ap (IC 95 %: de -13 a +26 %; 6 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | sin variación | – | – | 1,000 | 6 |
| el costo | no concluyente | +2,5 % | -6,8 a +12,6 | 1,000 | 6 |
| los tokens de entrada | no concluyente | +2,5 % | -7,0 a +12,8 | 1,000 | 6 |
| los tokens de salida | no concluyente | +0,8 % | -14,1 a +18,3 | 1,000 | 6 |
| los pasos | equivalencia | +0,4 % | -9,5 a +11,4 | 1,000 | 6 |
| la duración | no concluyente | +4,8 % | -12,5 a +25,5 | 1,000 | 6 |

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
| exp2-b6-admin-Ap-r1 | Ap | 03-us-admin-gestionar-salas | 1 | entra | 1 | 0,97 | 182 |  |
| exp2-b6-admin-Ap-r2 | Ap | 03-us-admin-gestionar-salas | 2 | entra | 1 | 0,89 | 189 |  |
| exp2-b6-admin-Ap-r3 | Ap | 03-us-admin-gestionar-salas | 3 | entra | 1 | 0,74 | 167 |  |
| exp2-b5-checkin-Ap-r1 | Ap | 03-us-checkin | 1 | entra | 1 | 1,04 | 157 |  |
| exp2-b5-checkin-Ap-r2 | Ap | 03-us-checkin | 2 | entra | 1 | 0,82 | 162 |  |
| exp2-b5-checkin-Ap-r3 | Ap | 03-us-checkin | 3 | entra | 1 | 0,97 | 217 |  |
| exp-b2-filtrar-Ap-r1 | Ap | 03-us-filtrar-salas | 1 | entra | 1 | 0,95 | 160 |  |
| exp-b2-filtrar-Ap-r2 | Ap | 03-us-filtrar-salas | 2 | entra | 1 | 0,78 | 171 |  |
| exp-b2-filtrar-Ap-r3 | Ap | 03-us-filtrar-salas | 3 | entra | 1 | 0,69 | 120 |  |
| exp-b3-login-Ap-r1 | Ap | 03-us-login-logout | 1 | entra | 1 | 2,02 | 343 |  |
| exp-b3-login-Ap-r2 | Ap | 03-us-login-logout | 2 | entra | 1 | 1,22 | 254 |  |
| exp-b3-login-Ap-r3 | Ap | 03-us-login-logout | 3 | entra | 1 | 1,68 | 235 |  |
| exp-b1-registro-Ap-r1 | Ap | 03-us-registro | 1 | entra | 1 | 1,13 | 213 |  |
| exp-b1-registro-Ap-r2 | Ap | 03-us-registro | 2 | entra | 1 | 0,87 | 147 |  |
| exp-b1-registro-Ap-r3 | Ap | 03-us-registro | 3 | entra | 1 | 0,92 | 159 |  |
| exp2-b4-reservar-Ap-r1 | Ap | 03-us-reservar-franja | 1 | entra | 1 | 1,09 | 202 |  |
| exp2-b4-reservar-Ap-r2 | Ap | 03-us-reservar-franja | 2 | entra | 1 | 1,72 | 440 |  |
| exp2-b4-reservar-Ap-r3 | Ap | 03-us-reservar-franja | 3 | entra | 1 | 1,46 | 349 |  |

Corridas de otros brazos, que no entran en esta comparación: B.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda.
