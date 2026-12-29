# Comparación: A contra D

Generado el 2026-12-29T12:42:17+00:00 con el generador en `0fa9569` a partir de `..\banco\corridas\final`.

- **A**: claude-sonnet-5-5/sin esfuerzo/basica
- **D**: claude-sonnet-5-5/sin esfuerzo/tests-primero

## Resultado

- **Eficiencia (a domina).** A domina a D en eficiencia: D empeora en el costo, los tokens de entrada, los tokens de salida, los pasos y la duración y no mejora más allá del margen en el resto (15 tareas).
- **Éxito (sin variación).** Guarda del éxito, de A a D: sin variación: todas las corridas de las dos versiones resolvieron su tarea.

## Facts

- No se puede comparar la tasa de éxito de A a D: todas las corridas de las dos versiones resolvieron su tarea (15 tareas).
- De A a D, el costo sube 12 % (IC 95 %: de +7 a +17 %; 15 tareas).
- De A a D, los tokens de entrada suben 29 % (IC 95 %: de +16 a +43 %; 15 tareas).
- De A a D, los tokens de salida suben 7 % (IC 95 %: de +4 a +11 %; 15 tareas).
- De A a D, los pasos suben 13 % (IC 95 %: de +6 a +21 %; 15 tareas).
- De A a D, la duración sube 11 % (IC 95 %: de +6 a +17 %; 15 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | sin variación | – | – | 1,000 | 15 |
| el costo | diferencia | +12,1 % | +7,5 a +17,0 | 0,000 | 15 |
| los tokens de entrada | diferencia | +28,7 % | +15,7 a +43,2 | 0,000 | 15 |
| los tokens de salida | diferencia | +7,4 % | +3,7 a +11,3 | 0,001 | 15 |
| los pasos | diferencia | +13,2 % | +6,3 a +20,7 | 0,001 | 15 |
| la duración | diferencia | +11,4 % | +6,2 a +16,7 | 0,000 | 15 |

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
| T01-D-01 | D | T01-cancelar-reserva | 1 | entra | 1 | 0,11 | 51 |  |
| T01-D-02 | D | T01-cancelar-reserva | 2 | entra | 1 | 0,11 | 44 |  |
| T01-D-03 | D | T01-cancelar-reserva | 3 | entra | 1 | 0,10 | 44 |  |
| T01-D-04 | D | T01-cancelar-reserva | 4 | entra | 1 | 0,11 | 41 |  |
| T01-D-05 | D | T01-cancelar-reserva | 5 | entra | 1 | 0,11 | 42 |  |
| T02-D-01 | D | T02-filtrar-clases | 1 | entra | 1 | 0,12 | 47 |  |
| T02-D-02 | D | T02-filtrar-clases | 2 | entra | 1 | 0,14 | 55 |  |
| T02-D-03 | D | T02-filtrar-clases | 3 | entra | 1 | 0,15 | 58 |  |
| T02-D-04 | D | T02-filtrar-clases | 4 | entra | 1 | 0,15 | 52 |  |
| T02-D-05 | D | T02-filtrar-clases | 5 | entra | 1 | 0,13 | 50 |  |
| T03-D-01 | D | T03-exportar-ocupacion | 1 | entra | 1 | 0,12 | 49 |  |
| T03-D-02 | D | T03-exportar-ocupacion | 2 | entra | 1 | 0,09 | 40 |  |
| T03-D-03 | D | T03-exportar-ocupacion | 3 | entra | 1 | 0,12 | 48 |  |
| T03-D-04 | D | T03-exportar-ocupacion | 4 | entra | 1 | 0,12 | 48 |  |
| T03-D-05 | D | T03-exportar-ocupacion | 5 | entra | 1 | 0,12 | 45 |  |
| T04-D-01 | D | T04-alta-de-socios | 1 | entra | 1 | 0,10 | 43 |  |
| T04-D-02 | D | T04-alta-de-socios | 2 | entra | 1 | 0,11 | 48 |  |
| T04-D-03 | D | T04-alta-de-socios | 3 | entra | 1 | 0,10 | 43 |  |
| T04-D-04 | D | T04-alta-de-socios | 4 | entra | 1 | 0,10 | 42 |  |
| T04-D-05 | D | T04-alta-de-socios | 5 | entra | 1 | 0,11 | 50 |  |
| T05-D-01 | D | T05-recordatorios | 1 | entra | 1 | 0,08 | 35 |  |
| T05-D-02 | D | T05-recordatorios | 2 | entra | 1 | 0,08 | 38 |  |
| T05-D-03 | D | T05-recordatorios | 3 | entra | 1 | 0,09 | 38 |  |
| T05-D-04 | D | T05-recordatorios | 4 | entra | 1 | 0,10 | 44 |  |
| T05-D-05 | D | T05-recordatorios | 5 | entra | 1 | 0,10 | 43 |  |
| T06-D-01 | D | T06-lista-de-espera | 1 | entra | 1 | 0,26 | 99 |  |
| T06-D-02 | D | T06-lista-de-espera | 2 | entra | 1 | 0,23 | 90 |  |
| T06-D-03 | D | T06-lista-de-espera | 3 | entra | 1 | 0,20 | 81 |  |
| T06-D-04 | D | T06-lista-de-espera | 4 | entra | 1 | 0,25 | 109 |  |
| T06-D-05 | D | T06-lista-de-espera | 5 | entra | 1 | 0,24 | 94 |  |
| T07-D-01 | D | T07-compra-de-creditos | 1 | entra | 1 | 0,21 | 89 |  |
| T07-D-02 | D | T07-compra-de-creditos | 2 | entra | 1 | 0,23 | 99 |  |
| T07-D-03 | D | T07-compra-de-creditos | 3 | entra | 1 | 0,22 | 94 |  |
| T07-D-04 | D | T07-compra-de-creditos | 4 | entra | 1 | 0,25 | 100 |  |
| T07-D-05 | D | T07-compra-de-creditos | 5 | entra | 1 | 0,20 | 86 |  |
| T08-D-01 | D | T08-convenios | 1 | entra | 1 | 0,19 | 79 |  |
| T08-D-02 | D | T08-convenios | 2 | entra | 1 | 0,13 | 51 |  |
| T08-D-03 | D | T08-convenios | 3 | entra | 1 | 0,14 | 58 |  |
| T08-D-04 | D | T08-convenios | 4 | entra | 1 | 0,14 | 56 |  |
| T08-D-05 | D | T08-convenios | 5 | entra | 1 | 0,21 | 116 |  |
| T09-D-01 | D | T09-horarios-corridos | 1 | entra | 1 | 0,10 | 42 |  |
| T09-D-02 | D | T09-horarios-corridos | 2 | entra | 1 | 0,11 | 47 |  |
| T09-D-03 | D | T09-horarios-corridos | 3 | entra | 1 | 0,09 | 41 |  |
| T09-D-04 | D | T09-horarios-corridos | 4 | entra | 1 | 0,11 | 43 |  |
| T09-D-05 | D | T09-horarios-corridos | 5 | entra | 1 | 0,06 | 28 |  |
| T10-D-01 | D | T10-reservas-simultaneas | 1 | entra | 1 | 0,13 | 62 |  |
| T10-D-02 | D | T10-reservas-simultaneas | 2 | entra | 1 | 0,12 | 60 |  |
| T10-D-03 | D | T10-reservas-simultaneas | 3 | entra | 1 | 0,12 | 57 |  |
| T10-D-04 | D | T10-reservas-simultaneas | 4 | entra | 1 | 0,12 | 51 |  |
| T10-D-05 | D | T10-reservas-simultaneas | 5 | entra | 1 | 0,11 | 49 |  |
| T11-D-01 | D | T11-clases-recurrentes | 1 | entra | 1 | 0,25 | 102 |  |
| T11-D-02 | D | T11-clases-recurrentes | 2 | entra | 1 | 0,25 | 100 |  |
| T11-D-03 | D | T11-clases-recurrentes | 3 | entra | 1 | 0,29 | 116 |  |
| T11-D-04 | D | T11-clases-recurrentes | 4 | entra | 1 | 0,23 | 107 |  |
| T11-D-05 | D | T11-clases-recurrentes | 5 | entra | 1 | 0,26 | 104 |  |
| T12-D-01 | D | T12-suplencias | 1 | entra | 1 | 0,19 | 81 |  |
| T12-D-02 | D | T12-suplencias | 2 | entra | 1 | 0,20 | 81 |  |
| T12-D-03 | D | T12-suplencias | 3 | entra | 1 | 0,19 | 86 |  |
| T12-D-04 | D | T12-suplencias | 4 | entra | 1 | 0,21 | 82 |  |
| T12-D-05 | D | T12-suplencias | 5 | entra | 1 | 0,17 | 80 |  |
| T13-D-01 | D | T13-calendario | 1 | entra | 1 | 0,15 | 64 |  |
| T13-D-02 | D | T13-calendario | 2 | entra | 1 | 0,13 | 58 |  |
| T13-D-03 | D | T13-calendario | 3 | entra | 1 | 0,16 | 63 |  |
| T13-D-04 | D | T13-calendario | 4 | entra | 1 | 0,16 | 70 |  |
| T13-D-05 | D | T13-calendario | 5 | entra | 1 | 0,15 | 59 |  |
| T14-D-01 | D | T14-importar-socios | 1 | entra | 1 | 0,18 | 73 |  |
| T14-D-02 | D | T14-importar-socios | 2 | entra | 1 | 0,22 | 94 |  |
| T14-D-03 | D | T14-importar-socios | 3 | entra | 1 | 0,18 | 74 |  |
| T14-D-04 | D | T14-importar-socios | 4 | entra | 1 | 0,19 | 87 |  |
| T14-D-05 | D | T14-importar-socios | 5 | entra | 1 | 0,17 | 74 |  |
| T15-D-01 | D | T15-auditoria | 1 | entra | 1 | 0,22 | 80 |  |
| T15-D-02 | D | T15-auditoria | 2 | entra | 1 | 0,18 | 72 |  |
| T15-D-03 | D | T15-auditoria | 3 | entra | 1 | 0,21 | 78 |  |
| T15-D-04 | D | T15-auditoria | 4 | entra | 1 | 0,22 | 74 |  |
| T15-D-05 | D | T15-auditoria | 5 | entra | 1 | 0,20 | 70 |  |

Corridas de otros brazos, que no entran en esta comparación: B, C, E, H.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda. Todos los facts son observaciones: describen lo que se midió en estas corridas y no explican la causa.
