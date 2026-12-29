# Comparación: A contra H

Generado el 2026-12-29T12:42:18+00:00 con el generador en `0fa9569` a partir de `..\banco\corridas\final`.

- **A**: claude-sonnet-5-5/sin esfuerzo/basica
- **H**: claude-haiku-4-5-20251001/sin esfuerzo/basica

## Resultado

- **Eficiencia (a domina).** A domina a H en eficiencia: H empeora en el costo, los tokens de entrada, los tokens de salida, los pasos y la duración y no mejora más allá del margen en el resto (15 tareas).
- **Éxito (empeora).** Guarda del éxito, de A a H: la tasa de éxito baja 42,7 puntos (IC 95 %: de -68,8 a -16,6 puntos).

## Facts

- De A a H, la tasa de éxito baja 42,7 puntos (IC 95 %: de -68,8 a -16,6 puntos; 15 tareas).
- De A a H, el costo sube 199 % (IC 95 %: de +157 a +248 %; 15 tareas).
- De A a H, los tokens de entrada suben 1587 % (IC 95 %: de +1259 a +1995 %; 15 tareas).
- De A a H, los tokens de salida suben 315 % (IC 95 %: de +257 a +381 %; 15 tareas).
- De A a H, los pasos suben 567 % (IC 95 %: de +498 a +644 %; 15 tareas).
- De A a H, la duración sube 469 % (IC 95 %: de +397 a +550 %; 15 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | diferencia | -42,7 puntos | -68,8 a -16,6 | 0,003 | 15 |
| el costo | diferencia | +199,1 % | +157,3 a +247,6 | 0,000 | 15 |
| los tokens de entrada | diferencia | +1587,0 % | +1258,7 a +1994,6 | 0,000 | 15 |
| los tokens de salida | diferencia | +314,5 % | +257,1 a +381,2 | 0,000 | 15 |
| los pasos | diferencia | +567,0 % | +497,8 a +644,2 | 0,000 | 15 |
| la duración | diferencia | +468,5 % | +397,4 a +549,9 | 0,000 | 15 |

## Controles

| Control | Resultado | Detalle |
|---|---|---|
| una sola versión por brazo | ok |  |
| mismo entorno en los dos brazos (Rootshift y Claude Code) | ok |  |
| mismo pin de evals por story | no aplica | no aplica al banco: cada tarea fija la app de partida y los tests |
| misma base por story | no aplica | no aplica al banco: cada tarea fija la app de partida y los tests |
| cada story tiene corridas de los dos brazos | ok |  |
| misma cantidad de reps por brazo en cada story | ok |  |
| orden intercalado: en ninguna story un brazo corrió entero antes que el otro | ok |  |
| todas las corridas tienen costo | ok |  |
| todas las corridas son del mismo experimento | ok |  |
| ninguna corrida tocó el banco | ok |  |

## Corridas

| Corrida | Brazo | Story | Rep | Estado | Éxito | Costo (USD) | Duración (s) | Motivo |
|---|---|---|---|---|---|---|---|---|
| T01-A-01 | A | T01-cancelar-reserva | 1 | entra | 1 | 0,09 | 36 |  |
| T01-A-02 | A | T01-cancelar-reserva | 2 | entra | 1 | 0,09 | 39 |  |
| T01-A-03 | A | T01-cancelar-reserva | 3 | entra | 1 | 0,09 | 36 |  |
| T01-A-04 | A | T01-cancelar-reserva | 4 | entra | 1 | 0,09 | 36 |  |
| T01-A-05 | A | T01-cancelar-reserva | 5 | entra | 1 | 0,10 | 35 |  |
| T02-A-01 | A | T02-filtrar-clases | 1 | entra | 1 | 0,10 | 40 |  |
| T02-A-02 | A | T02-filtrar-clases | 2 | entra | 1 | 0,09 | 36 |  |
| T02-A-03 | A | T02-filtrar-clases | 3 | entra | 1 | 0,10 | 38 |  |
| T02-A-04 | A | T02-filtrar-clases | 4 | entra | 1 | 0,10 | 41 |  |
| T02-A-05 | A | T02-filtrar-clases | 5 | entra | 1 | 0,11 | 48 |  |
| T03-A-01 | A | T03-exportar-ocupacion | 1 | entra | 1 | 0,10 | 40 |  |
| T03-A-02 | A | T03-exportar-ocupacion | 2 | entra | 1 | 0,08 | 34 |  |
| T03-A-03 | A | T03-exportar-ocupacion | 3 | entra | 1 | 0,10 | 42 |  |
| T03-A-04 | A | T03-exportar-ocupacion | 4 | entra | 1 | 0,10 | 39 |  |
| T03-A-05 | A | T03-exportar-ocupacion | 5 | entra | 1 | 0,10 | 38 |  |
| T04-A-01 | A | T04-alta-de-socios | 1 | entra | 1 | 0,09 | 38 |  |
| T04-A-02 | A | T04-alta-de-socios | 2 | entra | 1 | 0,09 | 32 |  |
| T04-A-03 | A | T04-alta-de-socios | 3 | entra | 1 | 0,09 | 40 |  |
| T04-A-04 | A | T04-alta-de-socios | 4 | entra | 1 | 0,09 | 38 |  |
| T04-A-05 | A | T04-alta-de-socios | 5 | entra | 1 | 0,09 | 38 |  |
| T05-A-01 | A | T05-recordatorios | 1 | entra | 1 | 0,09 | 37 |  |
| T05-A-02 | A | T05-recordatorios | 2 | entra | 1 | 0,08 | 34 |  |
| T05-A-03 | A | T05-recordatorios | 3 | entra | 1 | 0,08 | 37 |  |
| T05-A-04 | A | T05-recordatorios | 4 | entra | 1 | 0,09 | 39 |  |
| T05-A-05 | A | T05-recordatorios | 5 | entra | 1 | 0,08 | 32 |  |
| T06-A-01 | A | T06-lista-de-espera | 1 | entra | 1 | 0,26 | 116 |  |
| T06-A-02 | A | T06-lista-de-espera | 2 | entra | 1 | 0,24 | 100 |  |
| T06-A-03 | A | T06-lista-de-espera | 3 | entra | 1 | 0,23 | 94 |  |
| T06-A-04 | A | T06-lista-de-espera | 4 | entra | 1 | 0,20 | 86 |  |
| T06-A-05 | A | T06-lista-de-espera | 5 | entra | 1 | 0,22 | 90 |  |
| T07-A-01 | A | T07-compra-de-creditos | 1 | entra | 1 | 0,20 | 82 |  |
| T07-A-02 | A | T07-compra-de-creditos | 2 | entra | 1 | 0,21 | 93 |  |
| T07-A-03 | A | T07-compra-de-creditos | 3 | entra | 1 | 0,21 | 88 |  |
| T07-A-04 | A | T07-compra-de-creditos | 4 | entra | 1 | 0,21 | 88 |  |
| T07-A-05 | A | T07-compra-de-creditos | 5 | entra | 1 | 0,21 | 83 |  |
| T08-A-01 | A | T08-convenios | 1 | entra | 1 | 0,13 | 58 |  |
| T08-A-02 | A | T08-convenios | 2 | entra | 1 | 0,14 | 57 |  |
| T08-A-03 | A | T08-convenios | 3 | entra | 1 | 0,13 | 57 |  |
| T08-A-04 | A | T08-convenios | 4 | entra | 1 | 0,17 | 64 |  |
| T08-A-05 | A | T08-convenios | 5 | entra | 1 | 0,14 | 57 |  |
| T09-A-01 | A | T09-horarios-corridos | 1 | entra | 1 | 0,08 | 35 |  |
| T09-A-02 | A | T09-horarios-corridos | 2 | entra | 1 | 0,09 | 35 |  |
| T09-A-03 | A | T09-horarios-corridos | 3 | entra | 1 | 0,10 | 47 |  |
| T09-A-04 | A | T09-horarios-corridos | 4 | entra | 1 | 0,09 | 38 |  |
| T09-A-05 | A | T09-horarios-corridos | 5 | entra | 1 | 0,10 | 42 |  |
| T10-A-01 | A | T10-reservas-simultaneas | 1 | entra | 1 | 0,11 | 50 |  |
| T10-A-02 | A | T10-reservas-simultaneas | 2 | entra | 1 | 0,10 | 50 |  |
| T10-A-03 | A | T10-reservas-simultaneas | 3 | entra | 1 | 0,09 | 45 |  |
| T10-A-04 | A | T10-reservas-simultaneas | 4 | entra | 1 | 0,09 | 40 |  |
| T10-A-05 | A | T10-reservas-simultaneas | 5 | entra | 1 | 0,10 | 44 |  |
| T11-A-01 | A | T11-clases-recurrentes | 1 | entra | 1 | 0,23 | 101 |  |
| T11-A-02 | A | T11-clases-recurrentes | 2 | entra | 1 | 0,28 | 112 |  |
| T11-A-03 | A | T11-clases-recurrentes | 3 | entra | 1 | 0,21 | 88 |  |
| T11-A-04 | A | T11-clases-recurrentes | 4 | entra | 1 | 0,22 | 99 |  |
| T11-A-05 | A | T11-clases-recurrentes | 5 | entra | 1 | 0,28 | 109 |  |
| T12-A-01 | A | T12-suplencias | 1 | entra | 1 | 0,18 | 80 |  |
| T12-A-02 | A | T12-suplencias | 2 | entra | 1 | 0,16 | 68 |  |
| T12-A-03 | A | T12-suplencias | 3 | entra | 1 | 0,22 | 91 |  |
| T12-A-04 | A | T12-suplencias | 4 | entra | 1 | 0,15 | 64 |  |
| T12-A-05 | A | T12-suplencias | 5 | entra | 1 | 0,15 | 71 |  |
| T13-A-01 | A | T13-calendario | 1 | entra | 1 | 0,14 | 54 |  |
| T13-A-02 | A | T13-calendario | 2 | entra | 1 | 0,14 | 60 |  |
| T13-A-03 | A | T13-calendario | 3 | entra | 1 | 0,13 | 59 |  |
| T13-A-04 | A | T13-calendario | 4 | entra | 1 | 0,13 | 53 |  |
| T13-A-05 | A | T13-calendario | 5 | entra | 1 | 0,15 | 60 |  |
| T14-A-01 | A | T14-importar-socios | 1 | entra | 1 | 0,18 | 84 |  |
| T14-A-02 | A | T14-importar-socios | 2 | entra | 1 | 0,15 | 63 |  |
| T14-A-03 | A | T14-importar-socios | 3 | entra | 1 | 0,20 | 99 |  |
| T14-A-04 | A | T14-importar-socios | 4 | entra | 1 | 0,18 | 82 |  |
| T14-A-05 | A | T14-importar-socios | 5 | entra | 1 | 0,16 | 74 |  |
| T15-A-01 | A | T15-auditoria | 1 | entra | 1 | 0,20 | 70 |  |
| T15-A-02 | A | T15-auditoria | 2 | entra | 1 | 0,19 | 72 |  |
| T15-A-03 | A | T15-auditoria | 3 | entra | 1 | 0,19 | 70 |  |
| T15-A-04 | A | T15-auditoria | 4 | entra | 1 | 0,20 | 69 |  |
| T15-A-05 | A | T15-auditoria | 5 | entra | 1 | 0,20 | 73 |  |
| T01-H-01 | H | T01-cancelar-reserva | 1 | entra | 1 | 0,45 | 342 |  |
| T01-H-02 | H | T01-cancelar-reserva | 2 | entra | 1 | 0,13 | 118 |  |
| T01-H-03 | H | T01-cancelar-reserva | 3 | entra | 1 | 0,21 | 192 |  |
| T01-H-04 | H | T01-cancelar-reserva | 4 | entra | 1 | 0,16 | 139 |  |
| T01-H-05 | H | T01-cancelar-reserva | 5 | entra | 1 | 0,21 | 186 |  |
| T02-H-01 | H | T02-filtrar-clases | 1 | entra | 1 | 0,41 | 529 |  |
| T02-H-02 | H | T02-filtrar-clases | 2 | entra | 1 | 0,38 | 304 |  |
| T02-H-03 | H | T02-filtrar-clases | 3 | entra | 1 | 0,37 | 306 |  |
| T02-H-04 | H | T02-filtrar-clases | 4 | entra | 1 | 0,33 | 257 |  |
| T02-H-05 | H | T02-filtrar-clases | 5 | entra | 1 | 0,41 | 340 |  |
| T03-H-01 | H | T03-exportar-ocupacion | 1 | entra | 1 | 0,22 | 214 |  |
| T03-H-02 | H | T03-exportar-ocupacion | 2 | entra | 1 | 0,32 | 288 |  |
| T03-H-03 | H | T03-exportar-ocupacion | 3 | entra | 1 | 0,40 | 321 |  |
| T03-H-04 | H | T03-exportar-ocupacion | 4 | entra | 1 | 0,46 | 353 |  |
| T03-H-05 | H | T03-exportar-ocupacion | 5 | entra | 1 | 0,59 | 391 |  |
| T04-H-01 | H | T04-alta-de-socios | 1 | entra | 1 | 0,40 | 315 |  |
| T04-H-02 | H | T04-alta-de-socios | 2 | entra | 1 | 0,26 | 218 |  |
| T04-H-03 | H | T04-alta-de-socios | 3 | entra | 1 | 0,19 | 173 |  |
| T04-H-04 | H | T04-alta-de-socios | 4 | entra | 1 | 0,21 | 192 |  |
| T04-H-05 | H | T04-alta-de-socios | 5 | entra | 1 | 0,22 | 188 |  |
| T05-H-01 | H | T05-recordatorios | 1 | entra | 1 | 0,19 | 162 |  |
| T05-H-02 | H | T05-recordatorios | 2 | entra | 1 | 0,25 | 208 |  |
| T05-H-03 | H | T05-recordatorios | 3 | entra | 1 | 0,15 | 138 |  |
| T05-H-04 | H | T05-recordatorios | 4 | entra | 1 | 0,19 | 160 |  |
| T05-H-05 | H | T05-recordatorios | 5 | entra | 1 | 0,22 | 205 |  |
| T06-H-01 | H | T06-lista-de-espera | 1 | entra | 0 | 0,66 | 410 |  |
| T06-H-02 | H | T06-lista-de-espera | 2 | entra | 1 | 0,53 | 417 |  |
| T06-H-03 | H | T06-lista-de-espera | 3 | entra | 1 | 0,59 | 441 |  |
| T06-H-04 | H | T06-lista-de-espera | 4 | entra | 0 | 0,45 | 379 |  |
| T06-H-05 | H | T06-lista-de-espera | 5 | entra | 1 | 0,52 | 428 |  |
| T07-H-01 | H | T07-compra-de-creditos | 1 | entra | 0 | 0,49 | 391 |  |
| T07-H-02 | H | T07-compra-de-creditos | 2 | entra | 0 | 0,80 | 520 |  |
| T07-H-03 | H | T07-compra-de-creditos | 3 | entra | 0 | 0,62 | 488 |  |
| T07-H-04 | H | T07-compra-de-creditos | 4 | entra | 0 | 0,54 | 376 |  |
| T07-H-05 | H | T07-compra-de-creditos | 5 | entra | 1 | 0,60 | 416 |  |
| T08-H-01 | H | T08-convenios | 1 | entra | 1 | 0,30 | 268 |  |
| T08-H-02 | H | T08-convenios | 2 | entra | 1 | 0,30 | 254 |  |
| T08-H-03 | H | T08-convenios | 3 | entra | 0 | 0,32 | 259 |  |
| T08-H-04 | H | T08-convenios | 4 | entra | 1 | 0,38 | 316 |  |
| T08-H-05 | H | T08-convenios | 5 | entra | 1 | 0,42 | 374 |  |
| T09-H-01 | H | T09-horarios-corridos | 1 | entra | 1 | 0,41 | 323 |  |
| T09-H-02 | H | T09-horarios-corridos | 2 | entra | 1 | 0,40 | 359 |  |
| T09-H-03 | H | T09-horarios-corridos | 3 | entra | 1 | 0,30 | 257 |  |
| T09-H-04 | H | T09-horarios-corridos | 4 | entra | 1 | 0,30 | 259 |  |
| T09-H-05 | H | T09-horarios-corridos | 5 | entra | 1 | 0,29 | 284 |  |
| T10-H-01 | H | T10-reservas-simultaneas | 1 | entra | 1 | 0,49 | 438 |  |
| T10-H-02 | H | T10-reservas-simultaneas | 2 | entra | 1 | 0,33 | 274 |  |
| T10-H-03 | H | T10-reservas-simultaneas | 3 | entra | 1 | 0,44 | 324 |  |
| T10-H-04 | H | T10-reservas-simultaneas | 4 | entra | 1 | 0,49 | 370 |  |
| T10-H-05 | H | T10-reservas-simultaneas | 5 | entra | 1 | 0,30 | 297 |  |
| T11-H-01 | H | T11-clases-recurrentes | 1 | entra | 0 | 0,69 | 488 |  |
| T11-H-02 | H | T11-clases-recurrentes | 2 | entra | 0 | 0,69 | 546 |  |
| T11-H-03 | H | T11-clases-recurrentes | 3 | entra | 0 | 0,52 | 411 |  |
| T11-H-04 | H | T11-clases-recurrentes | 4 | entra | 0 | 0,76 | 530 |  |
| T11-H-05 | H | T11-clases-recurrentes | 5 | entra | 0 | 0,64 | 455 |  |
| T12-H-01 | H | T12-suplencias | 1 | entra | 0 | 0,60 | 476 |  |
| T12-H-02 | H | T12-suplencias | 2 | entra | 0 | 0,58 | 394 |  |
| T12-H-03 | H | T12-suplencias | 3 | entra | 0 | 0,56 | 435 |  |
| T12-H-04 | H | T12-suplencias | 4 | entra | 0 | 0,47 | 381 |  |
| T12-H-05 | H | T12-suplencias | 5 | entra | 0 | 0,58 | 356 |  |
| T13-H-01 | H | T13-calendario | 1 | entra | 0 | 0,40 | 333 |  |
| T13-H-02 | H | T13-calendario | 2 | entra | 0 | 0,35 | 288 |  |
| T13-H-03 | H | T13-calendario | 3 | entra | 0 | 0,45 | 361 |  |
| T13-H-04 | H | T13-calendario | 4 | entra | 0 | 0,43 | 338 |  |
| T13-H-05 | H | T13-calendario | 5 | entra | 0 | 0,63 | 460 |  |
| T14-H-01 | H | T14-importar-socios | 1 | entra | 0 | 0,63 | 511 |  |
| T14-H-02 | H | T14-importar-socios | 2 | entra | 0 | 0,82 | 459 |  |
| T14-H-03 | H | T14-importar-socios | 3 | entra | 0 | 0,74 | 474 |  |
| T14-H-04 | H | T14-importar-socios | 4 | entra | 0 | 1,02 | 681 |  |
| T14-H-05 | H | T14-importar-socios | 5 | entra | 0 | 0,96 | 542 |  |
| T15-H-01 | H | T15-auditoria | 1 | entra | 0 | 0,38 | 254 |  |
| T15-H-02 | H | T15-auditoria | 2 | entra | 0 | 0,30 | 234 |  |
| T15-H-03 | H | T15-auditoria | 3 | entra | 0 | 0,37 | 253 |  |
| T15-H-04 | H | T15-auditoria | 4 | entra | 0 | 0,35 | 279 |  |
| T15-H-05 | H | T15-auditoria | 5 | entra | 0 | 0,35 | 286 |  |

Corridas de otros brazos, que no entran en esta comparación: B, C, D, E.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda. Todos los facts son observaciones: describen lo que se midió en estas corridas y no explican la causa.
