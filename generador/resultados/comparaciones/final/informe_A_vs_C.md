# Comparación: A contra C

Generado el 2026-12-29T12:42:17+00:00 con el generador en `0fa9569` a partir de `..\banco\corridas\final`.

- **A**: claude-sonnet-5-5/sin esfuerzo/basica
- **C**: claude-sonnet-5-5/high/basica

## Resultado

- **Eficiencia (a domina).** A domina a C en eficiencia: C empeora en el costo, los tokens de entrada, los tokens de salida, los pasos y la duración y no mejora más allá del margen en el resto (15 tareas).
- **Éxito (sin variación).** Guarda del éxito, de A a C: sin variación: todas las corridas de las dos versiones resolvieron su tarea.

## Facts

- No se puede comparar la tasa de éxito de A a C: todas las corridas de las dos versiones resolvieron su tarea (15 tareas).
- De A a C, el costo sube 44 % (IC 95 %: de +35 a +55 %; 15 tareas).
- De A a C, los tokens de entrada suben 69 % (IC 95 %: de +51 a +89 %; 15 tareas).
- De A a C, los tokens de salida suben 50 % (IC 95 %: de +39 a +61 %; 15 tareas).
- De A a C, los pasos suben 35 % (IC 95 %: de +26 a +45 %; 15 tareas).
- De A a C, la duración sube 49 % (IC 95 %: de +38 a +61 %; 15 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | sin variación | – | – | 1,000 | 15 |
| el costo | diferencia | +44,4 % | +34,6 a +54,9 | 0,000 | 15 |
| los tokens de entrada | diferencia | +68,9 % | +51,0 a +88,9 | 0,000 | 15 |
| los tokens de salida | diferencia | +49,6 % | +38,7 a +61,4 | 0,000 | 15 |
| los pasos | diferencia | +35,0 % | +25,5 a +45,2 | 0,000 | 15 |
| la duración | diferencia | +48,7 % | +37,7 a +60,6 | 0,000 | 15 |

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
| T01-C-01 | C | T01-cancelar-reserva | 1 | entra | 1 | 0,12 | 49 |  |
| T01-C-02 | C | T01-cancelar-reserva | 2 | entra | 1 | 0,11 | 44 |  |
| T01-C-03 | C | T01-cancelar-reserva | 3 | entra | 1 | 0,12 | 45 |  |
| T01-C-04 | C | T01-cancelar-reserva | 4 | entra | 1 | 0,11 | 46 |  |
| T01-C-05 | C | T01-cancelar-reserva | 5 | entra | 1 | 0,13 | 48 |  |
| T02-C-01 | C | T02-filtrar-clases | 1 | entra | 1 | 0,21 | 87 |  |
| T02-C-02 | C | T02-filtrar-clases | 2 | entra | 1 | 0,16 | 70 |  |
| T02-C-03 | C | T02-filtrar-clases | 3 | entra | 1 | 0,15 | 62 |  |
| T02-C-04 | C | T02-filtrar-clases | 4 | entra | 1 | 0,18 | 78 |  |
| T02-C-05 | C | T02-filtrar-clases | 5 | entra | 1 | 0,17 | 69 |  |
| T03-C-01 | C | T03-exportar-ocupacion | 1 | entra | 1 | 0,15 | 58 |  |
| T03-C-02 | C | T03-exportar-ocupacion | 2 | entra | 1 | 0,14 | 56 |  |
| T03-C-03 | C | T03-exportar-ocupacion | 3 | entra | 1 | 0,15 | 70 |  |
| T03-C-04 | C | T03-exportar-ocupacion | 4 | entra | 1 | 0,14 | 62 |  |
| T03-C-05 | C | T03-exportar-ocupacion | 5 | entra | 1 | 0,13 | 59 |  |
| T04-C-01 | C | T04-alta-de-socios | 1 | entra | 1 | 0,11 | 47 |  |
| T04-C-02 | C | T04-alta-de-socios | 2 | entra | 1 | 0,11 | 47 |  |
| T04-C-03 | C | T04-alta-de-socios | 3 | entra | 1 | 0,09 | 41 |  |
| T04-C-04 | C | T04-alta-de-socios | 4 | entra | 1 | 0,11 | 48 |  |
| T04-C-05 | C | T04-alta-de-socios | 5 | entra | 1 | 0,11 | 48 |  |
| T05-C-01 | C | T05-recordatorios | 1 | entra | 1 | 0,11 | 46 |  |
| T05-C-02 | C | T05-recordatorios | 2 | entra | 1 | 0,11 | 42 |  |
| T05-C-03 | C | T05-recordatorios | 3 | entra | 1 | 0,09 | 44 |  |
| T05-C-04 | C | T05-recordatorios | 4 | entra | 1 | 0,11 | 44 |  |
| T05-C-05 | C | T05-recordatorios | 5 | entra | 1 | 0,13 | 51 |  |
| T06-C-01 | C | T06-lista-de-espera | 1 | entra | 1 | 0,34 | 140 |  |
| T06-C-02 | C | T06-lista-de-espera | 2 | entra | 1 | 0,37 | 157 |  |
| T06-C-03 | C | T06-lista-de-espera | 3 | entra | 1 | 0,38 | 166 |  |
| T06-C-04 | C | T06-lista-de-espera | 4 | entra | 1 | 0,29 | 124 |  |
| T06-C-05 | C | T06-lista-de-espera | 5 | entra | 1 | 0,28 | 120 |  |
| T07-C-01 | C | T07-compra-de-creditos | 1 | entra | 1 | 0,33 | 141 |  |
| T07-C-02 | C | T07-compra-de-creditos | 2 | entra | 1 | 0,26 | 110 |  |
| T07-C-03 | C | T07-compra-de-creditos | 3 | entra | 1 | 0,30 | 135 |  |
| T07-C-04 | C | T07-compra-de-creditos | 4 | entra | 1 | 0,27 | 123 |  |
| T07-C-05 | C | T07-compra-de-creditos | 5 | entra | 1 | 0,24 | 100 |  |
| T08-C-01 | C | T08-convenios | 1 | entra | 1 | 0,22 | 137 |  |
| T08-C-02 | C | T08-convenios | 2 | entra | 1 | 0,19 | 84 |  |
| T08-C-03 | C | T08-convenios | 3 | entra | 1 | 0,18 | 77 |  |
| T08-C-04 | C | T08-convenios | 4 | entra | 1 | 0,20 | 86 |  |
| T08-C-05 | C | T08-convenios | 5 | entra | 1 | 0,23 | 148 |  |
| T09-C-01 | C | T09-horarios-corridos | 1 | entra | 1 | 0,13 | 52 |  |
| T09-C-02 | C | T09-horarios-corridos | 2 | entra | 1 | 0,13 | 56 |  |
| T09-C-03 | C | T09-horarios-corridos | 3 | entra | 1 | 0,13 | 53 |  |
| T09-C-04 | C | T09-horarios-corridos | 4 | entra | 1 | 0,11 | 44 |  |
| T09-C-05 | C | T09-horarios-corridos | 5 | entra | 1 | 0,11 | 47 |  |
| T10-C-01 | C | T10-reservas-simultaneas | 1 | entra | 1 | 0,19 | 80 |  |
| T10-C-02 | C | T10-reservas-simultaneas | 2 | entra | 1 | 0,15 | 71 |  |
| T10-C-03 | C | T10-reservas-simultaneas | 3 | entra | 1 | 0,16 | 75 |  |
| T10-C-04 | C | T10-reservas-simultaneas | 4 | entra | 1 | 0,18 | 84 |  |
| T10-C-05 | C | T10-reservas-simultaneas | 5 | entra | 1 | 0,18 | 77 |  |
| T11-C-01 | C | T11-clases-recurrentes | 1 | entra | 1 | 0,33 | 138 |  |
| T11-C-02 | C | T11-clases-recurrentes | 2 | entra | 1 | 0,39 | 162 |  |
| T11-C-03 | C | T11-clases-recurrentes | 3 | entra | 1 | 0,40 | 183 |  |
| T11-C-04 | C | T11-clases-recurrentes | 4 | entra | 1 | 0,46 | 200 |  |
| T11-C-05 | C | T11-clases-recurrentes | 5 | entra | 1 | 0,33 | 139 |  |
| T12-C-01 | C | T12-suplencias | 1 | entra | 1 | 0,28 | 122 |  |
| T12-C-02 | C | T12-suplencias | 2 | entra | 1 | 0,43 | 202 |  |
| T12-C-03 | C | T12-suplencias | 3 | entra | 1 | 0,30 | 148 |  |
| T12-C-04 | C | T12-suplencias | 4 | entra | 1 | 0,24 | 101 |  |
| T12-C-05 | C | T12-suplencias | 5 | entra | 1 | 0,32 | 143 |  |
| T13-C-01 | C | T13-calendario | 1 | entra | 1 | 0,17 | 76 |  |
| T13-C-02 | C | T13-calendario | 2 | entra | 1 | 0,21 | 99 |  |
| T13-C-03 | C | T13-calendario | 3 | entra | 1 | 0,17 | 80 |  |
| T13-C-04 | C | T13-calendario | 4 | entra | 1 | 0,17 | 80 |  |
| T13-C-05 | C | T13-calendario | 5 | entra | 1 | 0,18 | 86 |  |
| T14-C-01 | C | T14-importar-socios | 1 | entra | 1 | 0,26 | 111 |  |
| T14-C-02 | C | T14-importar-socios | 2 | entra | 1 | 0,27 | 119 |  |
| T14-C-03 | C | T14-importar-socios | 3 | entra | 1 | 0,27 | 121 |  |
| T14-C-04 | C | T14-importar-socios | 4 | entra | 1 | 0,23 | 109 |  |
| T14-C-05 | C | T14-importar-socios | 5 | entra | 1 | 0,25 | 121 |  |
| T15-C-01 | C | T15-auditoria | 1 | entra | 1 | 0,26 | 95 |  |
| T15-C-02 | C | T15-auditoria | 2 | entra | 1 | 0,25 | 96 |  |
| T15-C-03 | C | T15-auditoria | 3 | entra | 1 | 0,26 | 94 |  |
| T15-C-04 | C | T15-auditoria | 4 | entra | 1 | 0,27 | 98 |  |
| T15-C-05 | C | T15-auditoria | 5 | entra | 1 | 0,26 | 100 |  |

Corridas de otros brazos, que no entran en esta comparación: B, D, E, H.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda. Todos los facts son observaciones: describen lo que se midió en estas corridas y no explican la causa.
