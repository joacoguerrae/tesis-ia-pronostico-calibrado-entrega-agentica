# Comparación: A contra Ap

Generado el 2026-12-19T11:40:42+00:00 con el generador en `0c98d34` a partir de `b1runs, b2runs, b3runs, b4runs, b5runs, b6runs`.

- **A**: claude-sonnet-5-5/medium/239201ec
- **Ap**: claude-sonnet-5-5/medium/239201ec

## Resultado

- **Eficiencia (sin conclusión).** Sin conclusión de eficiencia entre A y Ap: no se puede descartar un cambio mayor que el margen en el costo, los tokens de entrada, los tokens de salida, los pasos y la duración (6 tareas).
- **Éxito (incierto).** Guarda del éxito, de A a Ap: no se puede descartar un cambio de más de 5 puntos en la tasa de éxito (IC 90 %: de -16,8 a +5,6 puntos).
- **Ojo: hubo corridas que terminaron sin entregar** (0 de 18 en A y 1 de 18 en Ap). Cuentan con éxito 0, y la eficiencia se calcula solo sobre las entregadas.

## Facts

- No se puede concluir si la tasa de éxito cambia de A a Ap (IC 95 %: de -19,8 a +8,7 puntos; 6 tareas).
- No se puede concluir si el costo cambia de A a Ap (IC 95 %: de -20 a +12 %; 6 tareas).
- No se puede concluir si los tokens de entrada cambian de A a Ap (IC 95 %: de -13 a +17 %; 6 tareas).
- No se puede concluir si los tokens de salida cambian de A a Ap (IC 95 %: de -29 a +15 %; 6 tareas).
- No se puede concluir si los pasos cambian de A a Ap (IC 95 %: de -19 a +10 %; 6 tareas).
- No se puede concluir si la duración cambia de A a Ap (IC 95 %: de -35 a -1 %; 6 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | no concluyente | -5,6 puntos | -19,8 a +8,7 | 0,529 | 6 |
| el costo | no concluyente | -5,2 % | -19,5 a +11,7 | 0,529 | 6 |
| los tokens de entrada | no concluyente | +1,0 % | -12,7 a +16,8 | 0,873 | 6 |
| los tokens de salida | no concluyente | -9,9 % | -29,4 a +14,8 | 0,529 | 6 |
| los pasos | no concluyente | -5,4 % | -18,6 a +10,0 | 0,529 | 6 |
| la duración | no concluyente | -19,5 % | -34,8 a -0,6 | 0,275 | 6 |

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
| todas las corridas entregaron | **NO** | Ap no entregó 1 en 03-us-reservar-franja |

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
| exp-b6-admin-Ap-r1 | Ap | 03-us-admin-gestionar-salas | 1 | entra | 1 | 0,85 | 125 |  |
| exp-b6-admin-Ap-r2 | Ap | 03-us-admin-gestionar-salas | 2 | entra | 1 | 1,18 | 194 |  |
| exp-b6-admin-Ap-r3 | Ap | 03-us-admin-gestionar-salas | 3 | entra | 1 | 1,23 | 215 |  |
| exp-b5-checkin-Ap-r1 | Ap | 03-us-checkin | 1 | entra | 1 | 1,14 | 206 |  |
| exp-b5-checkin-Ap-r2 | Ap | 03-us-checkin | 2 | entra | 1 | 1,18 | 243 |  |
| exp-b5-checkin-Ap-r3 | Ap | 03-us-checkin | 3 | entra | 1 | 0,94 | 185 |  |
| exp-b2-filtrar-Ap-r1 | Ap | 03-us-filtrar-salas | 1 | entra | 1 | 0,95 | 160 |  |
| exp-b2-filtrar-Ap-r2 | Ap | 03-us-filtrar-salas | 2 | entra | 1 | 0,78 | 171 |  |
| exp-b2-filtrar-Ap-r3 | Ap | 03-us-filtrar-salas | 3 | entra | 1 | 0,69 | 120 |  |
| exp-b3-login-Ap-r1 | Ap | 03-us-login-logout | 1 | entra | 1 | 2,02 | 343 |  |
| exp-b3-login-Ap-r2 | Ap | 03-us-login-logout | 2 | entra | 1 | 1,22 | 254 |  |
| exp-b3-login-Ap-r3 | Ap | 03-us-login-logout | 3 | entra | 1 | 1,68 | 235 |  |
| exp-b1-registro-Ap-r1 | Ap | 03-us-registro | 1 | entra | 1 | 1,13 | 213 |  |
| exp-b1-registro-Ap-r2 | Ap | 03-us-registro | 2 | entra | 1 | 0,87 | 147 |  |
| exp-b1-registro-Ap-r3 | Ap | 03-us-registro | 3 | entra | 1 | 0,92 | 159 |  |
| exp-b4-reservar-Ap-r1 | Ap | 03-us-reservar-franja | 1 | entra | 1 | 1,34 | 197 |  |
| exp-b4-reservar-Ap-r2 | Ap | 03-us-reservar-franja | 2 | entra | 1 | 1,01 | 176 |  |
| exp-b4-reservar-Ap-r3 | Ap | 03-us-reservar-franja | 3 | entra | 0 | – | – | no entregó: éxito 0, sin eficiencia (gastó USD 0,30) |

Corridas de otros brazos, que no entran en esta comparación: B.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda.
