# Comparación: A contra E

Generado el 2026-12-29T12:42:17+00:00 con el generador en `0fa9569` a partir de `..\banco\corridas\final`.

- **A**: claude-sonnet-5-5/sin esfuerzo/basica
- **E**: claude-sonnet-5-5/sin esfuerzo/sin-python

## Resultado

- **Eficiencia (sin conclusión).** Sin conclusión de eficiencia entre A y E: E empeora en el costo y los tokens de salida, pero no se puede descartar una mejora mayor que el margen en los tokens de entrada y los pasos (15 tareas).
- **Éxito (sin variación).** Guarda del éxito, de A a E: sin variación: todas las corridas de las dos versiones resolvieron su tarea.

## Facts

- No se puede comparar la tasa de éxito de A a E: todas las corridas de las dos versiones resolvieron su tarea (15 tareas).
- De A a E, el costo sube 10 % (IC 95 %: de +6 a +14 %; 15 tareas).
- No se puede concluir si los tokens de entrada cambian de A a E (IC 95 %: de -16 a +3 %; 15 tareas).
- De A a E, los tokens de salida suben 15 % (IC 95 %: de +11 a +19 %; 15 tareas).
- No se puede concluir si los pasos cambian de A a E (IC 95 %: de -12 a +0 %; 15 tareas).
- La duración es equivalente entre A y E: la diferencia queda dentro de ±10 % (IC 90 %: de +0 a +7 %; 15 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | sin variación | – | – | 1,000 | 15 |
| el costo | diferencia | +10,1 % | +6,1 a +14,3 | 0,000 | 15 |
| los tokens de entrada | no concluyente | -7,1 % | -16,0 a +2,7 | 0,167 | 15 |
| los tokens de salida | diferencia | +14,9 % | +10,7 a +19,2 | 0,000 | 15 |
| los pasos | no concluyente | -6,1 % | -12,2 a +0,4 | 0,103 | 15 |
| la duración | equivalencia | +3,8 % | -0,3 a +8,1 | 0,103 | 15 |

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
| T01-E-01 | E | T01-cancelar-reserva | 1 | entra | 1 | 0,11 | 42 |  |
| T01-E-02 | E | T01-cancelar-reserva | 2 | entra | 1 | 0,11 | 42 |  |
| T01-E-03 | E | T01-cancelar-reserva | 3 | entra | 1 | 0,09 | 36 |  |
| T01-E-04 | E | T01-cancelar-reserva | 4 | entra | 1 | 0,10 | 37 |  |
| T01-E-05 | E | T01-cancelar-reserva | 5 | entra | 1 | 0,10 | 39 |  |
| T02-E-01 | E | T02-filtrar-clases | 1 | entra | 1 | 0,13 | 49 |  |
| T02-E-02 | E | T02-filtrar-clases | 2 | entra | 1 | 0,12 | 46 |  |
| T02-E-03 | E | T02-filtrar-clases | 3 | entra | 1 | 0,12 | 44 |  |
| T02-E-04 | E | T02-filtrar-clases | 4 | entra | 1 | 0,13 | 49 |  |
| T02-E-05 | E | T02-filtrar-clases | 5 | entra | 1 | 0,13 | 46 |  |
| T03-E-01 | E | T03-exportar-ocupacion | 1 | entra | 1 | 0,11 | 44 |  |
| T03-E-02 | E | T03-exportar-ocupacion | 2 | entra | 1 | 0,10 | 43 |  |
| T03-E-03 | E | T03-exportar-ocupacion | 3 | entra | 1 | 0,09 | 38 |  |
| T03-E-04 | E | T03-exportar-ocupacion | 4 | entra | 1 | 0,12 | 49 |  |
| T03-E-05 | E | T03-exportar-ocupacion | 5 | entra | 1 | 0,13 | 46 |  |
| T04-E-01 | E | T04-alta-de-socios | 1 | entra | 1 | 0,10 | 42 |  |
| T04-E-02 | E | T04-alta-de-socios | 2 | entra | 1 | 0,09 | 32 |  |
| T04-E-03 | E | T04-alta-de-socios | 3 | entra | 1 | 0,09 | 35 |  |
| T04-E-04 | E | T04-alta-de-socios | 4 | entra | 1 | 0,09 | 34 |  |
| T04-E-05 | E | T04-alta-de-socios | 5 | entra | 1 | 0,11 | 42 |  |
| T05-E-01 | E | T05-recordatorios | 1 | entra | 1 | 0,08 | 32 |  |
| T05-E-02 | E | T05-recordatorios | 2 | entra | 1 | 0,08 | 31 |  |
| T05-E-03 | E | T05-recordatorios | 3 | entra | 1 | 0,10 | 43 |  |
| T05-E-04 | E | T05-recordatorios | 4 | entra | 1 | 0,09 | 40 |  |
| T05-E-05 | E | T05-recordatorios | 5 | entra | 1 | 0,10 | 36 |  |
| T06-E-01 | E | T06-lista-de-espera | 1 | entra | 1 | 0,22 | 89 |  |
| T06-E-02 | E | T06-lista-de-espera | 2 | entra | 1 | 0,27 | 114 |  |
| T06-E-03 | E | T06-lista-de-espera | 3 | entra | 1 | 0,24 | 92 |  |
| T06-E-04 | E | T06-lista-de-espera | 4 | entra | 1 | 0,23 | 87 |  |
| T06-E-05 | E | T06-lista-de-espera | 5 | entra | 1 | 0,23 | 88 |  |
| T07-E-01 | E | T07-compra-de-creditos | 1 | entra | 1 | 0,25 | 98 |  |
| T07-E-02 | E | T07-compra-de-creditos | 2 | entra | 1 | 0,22 | 86 |  |
| T07-E-03 | E | T07-compra-de-creditos | 3 | entra | 1 | 0,21 | 79 |  |
| T07-E-04 | E | T07-compra-de-creditos | 4 | entra | 1 | 0,25 | 105 |  |
| T07-E-05 | E | T07-compra-de-creditos | 5 | entra | 1 | 0,23 | 96 |  |
| T08-E-01 | E | T08-convenios | 1 | entra | 1 | 0,19 | 75 |  |
| T08-E-02 | E | T08-convenios | 2 | entra | 1 | 0,17 | 64 |  |
| T08-E-03 | E | T08-convenios | 3 | entra | 1 | 0,18 | 68 |  |
| T08-E-04 | E | T08-convenios | 4 | entra | 1 | 0,16 | 62 |  |
| T08-E-05 | E | T08-convenios | 5 | entra | 1 | 0,17 | 66 |  |
| T09-E-01 | E | T09-horarios-corridos | 1 | entra | 1 | 0,09 | 31 |  |
| T09-E-02 | E | T09-horarios-corridos | 2 | entra | 1 | 0,09 | 38 |  |
| T09-E-03 | E | T09-horarios-corridos | 3 | entra | 1 | 0,09 | 35 |  |
| T09-E-04 | E | T09-horarios-corridos | 4 | entra | 1 | 0,09 | 37 |  |
| T09-E-05 | E | T09-horarios-corridos | 5 | entra | 1 | 0,09 | 37 |  |
| T10-E-01 | E | T10-reservas-simultaneas | 1 | entra | 1 | 0,11 | 46 |  |
| T10-E-02 | E | T10-reservas-simultaneas | 2 | entra | 1 | 0,12 | 49 |  |
| T10-E-03 | E | T10-reservas-simultaneas | 3 | entra | 1 | 0,11 | 48 |  |
| T10-E-04 | E | T10-reservas-simultaneas | 4 | entra | 1 | 0,11 | 45 |  |
| T10-E-05 | E | T10-reservas-simultaneas | 5 | entra | 1 | 0,12 | 48 |  |
| T11-E-01 | E | T11-clases-recurrentes | 1 | entra | 1 | 0,22 | 85 |  |
| T11-E-02 | E | T11-clases-recurrentes | 2 | entra | 1 | 0,27 | 110 |  |
| T11-E-03 | E | T11-clases-recurrentes | 3 | entra | 1 | 0,29 | 116 |  |
| T11-E-04 | E | T11-clases-recurrentes | 4 | entra | 1 | 0,27 | 104 |  |
| T11-E-05 | E | T11-clases-recurrentes | 5 | entra | 1 | 0,28 | 107 |  |
| T12-E-01 | E | T12-suplencias | 1 | entra | 1 | 0,18 | 75 |  |
| T12-E-02 | E | T12-suplencias | 2 | entra | 1 | 0,20 | 90 |  |
| T12-E-03 | E | T12-suplencias | 3 | entra | 1 | 0,19 | 84 |  |
| T12-E-04 | E | T12-suplencias | 4 | entra | 1 | 0,21 | 83 |  |
| T12-E-05 | E | T12-suplencias | 5 | entra | 1 | 0,17 | 77 |  |
| T13-E-01 | E | T13-calendario | 1 | entra | 1 | 0,16 | 64 |  |
| T13-E-02 | E | T13-calendario | 2 | entra | 1 | 0,12 | 56 |  |
| T13-E-03 | E | T13-calendario | 3 | entra | 1 | 0,16 | 60 |  |
| T13-E-04 | E | T13-calendario | 4 | entra | 1 | 0,14 | 61 |  |
| T13-E-05 | E | T13-calendario | 5 | entra | 1 | 0,15 | 61 |  |
| T14-E-01 | E | T14-importar-socios | 1 | entra | 1 | 0,20 | 91 |  |
| T14-E-02 | E | T14-importar-socios | 2 | entra | 1 | 0,17 | 68 |  |
| T14-E-03 | E | T14-importar-socios | 3 | entra | 1 | 0,19 | 88 |  |
| T14-E-04 | E | T14-importar-socios | 4 | entra | 1 | 0,18 | 73 |  |
| T14-E-05 | E | T14-importar-socios | 5 | entra | 1 | 0,19 | 81 |  |
| T15-E-01 | E | T15-auditoria | 1 | entra | 1 | 0,20 | 65 |  |
| T15-E-02 | E | T15-auditoria | 2 | entra | 1 | 0,21 | 70 |  |
| T15-E-03 | E | T15-auditoria | 3 | entra | 1 | 0,19 | 67 |  |
| T15-E-04 | E | T15-auditoria | 4 | entra | 1 | 0,19 | 65 |  |
| T15-E-05 | E | T15-auditoria | 5 | entra | 1 | 0,21 | 69 |  |

Corridas de otros brazos, que no entran en esta comparación: B, C, D, H.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda. Todos los facts son observaciones: describen lo que se midió en estas corridas y no explican la causa.
