# Comparación: A contra B

Generado el 2026-12-29T12:42:17+00:00 con el generador en `0fa9569` a partir de `..\banco\corridas\final`.

- **A**: claude-sonnet-5-5/sin esfuerzo/basica
- **B**: claude-haiku-5-5/sin esfuerzo/basica

## Resultado

- **Eficiencia (trade-off).** Trade-off de eficiencia entre A y B: B mejora en el costo, pero empeora en los tokens de entrada, los tokens de salida, los pasos y la duración (15 tareas).
- **Éxito (equivalente).** Guarda del éxito, de A a B: la tasa de éxito es equivalente, dentro de ±5 puntos (IC 90 %: de -3,7 a +1,0 puntos).

## Facts

- La tasa de éxito es equivalente entre A y B: la diferencia queda dentro de ±5 puntos (IC 90 %: de -3,7 a +1,0 puntos; 15 tareas).
- De A a B, el costo baja 86 % (IC 95 %: de -88 a -84 %; 15 tareas).
- De A a B, los tokens de entrada suben 268 % (IC 95 %: de +205 a +343 %; 15 tareas).
- De A a B, los tokens de salida suben 174 % (IC 95 %: de +132 a +222 %; 15 tareas).
- De A a B, los pasos suben 84 % (IC 95 %: de +66 a +104 %; 15 tareas).
- De A a B, la duración sube 92 % (IC 95 %: de +59 a +130 %; 15 tareas).

| Métrica | Estado | Cambio | IC 95 % | q | Tareas |
|---|---|---|---|---|---|
| la tasa de éxito | equivalencia | -1,3 puntos | -4,2 a +1,5 | 0,334 | 15 |
| el costo | diferencia | -86,0 % | -88,1 a -83,6 | 0,000 | 15 |
| los tokens de entrada | diferencia | +267,6 % | +205,2 a +342,7 | 0,000 | 15 |
| los tokens de salida | diferencia | +173,5 % | +132,1 a +222,4 | 0,000 | 15 |
| los pasos | diferencia | +83,8 % | +66,0 a +103,6 | 0,000 | 15 |
| la duración | diferencia | +91,7 % | +59,4 a +130,5 | 0,000 | 15 |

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
| T01-B-01 | B | T01-cancelar-reserva | 1 | entra | 1 | 0,01 | 41 |  |
| T01-B-02 | B | T01-cancelar-reserva | 2 | entra | 1 | 0,01 | 39 |  |
| T01-B-03 | B | T01-cancelar-reserva | 3 | entra | 1 | 0,01 | 44 |  |
| T01-B-04 | B | T01-cancelar-reserva | 4 | entra | 1 | 0,01 | 40 |  |
| T01-B-05 | B | T01-cancelar-reserva | 5 | entra | 1 | 0,01 | 47 |  |
| T02-B-01 | B | T02-filtrar-clases | 1 | entra | 1 | 0,01 | 65 |  |
| T02-B-02 | B | T02-filtrar-clases | 2 | entra | 1 | 0,01 | 64 |  |
| T02-B-03 | B | T02-filtrar-clases | 3 | entra | 1 | 0,01 | 82 |  |
| T02-B-04 | B | T02-filtrar-clases | 4 | entra | 1 | 0,01 | 65 |  |
| T02-B-05 | B | T02-filtrar-clases | 5 | entra | 1 | 0,01 | 55 |  |
| T03-B-01 | B | T03-exportar-ocupacion | 1 | entra | 1 | 0,01 | 62 |  |
| T03-B-02 | B | T03-exportar-ocupacion | 2 | entra | 1 | 0,01 | 68 |  |
| T03-B-03 | B | T03-exportar-ocupacion | 3 | entra | 1 | 0,01 | 83 |  |
| T03-B-04 | B | T03-exportar-ocupacion | 4 | entra | 1 | 0,01 | 78 |  |
| T03-B-05 | B | T03-exportar-ocupacion | 5 | entra | 1 | 0,01 | 63 |  |
| T04-B-01 | B | T04-alta-de-socios | 1 | entra | 1 | 0,01 | 51 |  |
| T04-B-02 | B | T04-alta-de-socios | 2 | entra | 1 | 0,01 | 53 |  |
| T04-B-03 | B | T04-alta-de-socios | 3 | entra | 1 | 0,01 | 63 |  |
| T04-B-04 | B | T04-alta-de-socios | 4 | entra | 1 | 0,01 | 46 |  |
| T04-B-05 | B | T04-alta-de-socios | 5 | entra | 1 | 0,01 | 55 |  |
| T05-B-01 | B | T05-recordatorios | 1 | entra | 1 | 0,01 | 44 |  |
| T05-B-02 | B | T05-recordatorios | 2 | entra | 1 | 0,01 | 52 |  |
| T05-B-03 | B | T05-recordatorios | 3 | entra | 1 | 0,01 | 41 |  |
| T05-B-04 | B | T05-recordatorios | 4 | entra | 1 | 0,01 | 50 |  |
| T05-B-05 | B | T05-recordatorios | 5 | entra | 1 | 0,01 | 57 |  |
| T06-B-01 | B | T06-lista-de-espera | 1 | entra | 1 | 0,03 | 175 |  |
| T06-B-02 | B | T06-lista-de-espera | 2 | entra | 1 | 0,04 | 182 |  |
| T06-B-03 | B | T06-lista-de-espera | 3 | entra | 1 | 0,04 | 208 |  |
| T06-B-04 | B | T06-lista-de-espera | 4 | entra | 1 | 0,04 | 188 |  |
| T06-B-05 | B | T06-lista-de-espera | 5 | entra | 1 | 0,04 | 190 |  |
| T07-B-01 | B | T07-compra-de-creditos | 1 | entra | 1 | 0,03 | 144 |  |
| T07-B-02 | B | T07-compra-de-creditos | 2 | entra | 1 | 0,04 | 180 |  |
| T07-B-03 | B | T07-compra-de-creditos | 3 | entra | 1 | 0,04 | 188 |  |
| T07-B-04 | B | T07-compra-de-creditos | 4 | entra | 1 | 0,04 | 218 |  |
| T07-B-05 | B | T07-compra-de-creditos | 5 | entra | 1 | 0,04 | 192 |  |
| T08-B-01 | B | T08-convenios | 1 | entra | 1 | 0,02 | 158 |  |
| T08-B-02 | B | T08-convenios | 2 | entra | 1 | 0,02 | 144 |  |
| T08-B-03 | B | T08-convenios | 3 | entra | 1 | 0,02 | 95 |  |
| T08-B-04 | B | T08-convenios | 4 | entra | 1 | 0,03 | 222 |  |
| T08-B-05 | B | T08-convenios | 5 | entra | 1 | 0,02 | 193 |  |
| T09-B-01 | B | T09-horarios-corridos | 1 | entra | 1 | 0,01 | 71 |  |
| T09-B-02 | B | T09-horarios-corridos | 2 | entra | 1 | 0,01 | 65 |  |
| T09-B-03 | B | T09-horarios-corridos | 3 | entra | 1 | 0,01 | 51 |  |
| T09-B-04 | B | T09-horarios-corridos | 4 | entra | 1 | 0,01 | 64 |  |
| T09-B-05 | B | T09-horarios-corridos | 5 | entra | 1 | 0,01 | 62 |  |
| T10-B-01 | B | T10-reservas-simultaneas | 1 | entra | 1 | 0,01 | 72 |  |
| T10-B-02 | B | T10-reservas-simultaneas | 2 | entra | 1 | 0,01 | 94 |  |
| T10-B-03 | B | T10-reservas-simultaneas | 3 | entra | 1 | 0,01 | 81 |  |
| T10-B-04 | B | T10-reservas-simultaneas | 4 | entra | 1 | 0,01 | 62 |  |
| T10-B-05 | B | T10-reservas-simultaneas | 5 | entra | 1 | 0,01 | 78 |  |
| T11-B-01 | B | T11-clases-recurrentes | 1 | entra | 1 | 0,04 | 200 |  |
| T11-B-02 | B | T11-clases-recurrentes | 2 | entra | 1 | 0,03 | 169 |  |
| T11-B-03 | B | T11-clases-recurrentes | 3 | entra | 1 | 0,04 | 225 |  |
| T11-B-04 | B | T11-clases-recurrentes | 4 | entra | 1 | 0,04 | 230 |  |
| T11-B-05 | B | T11-clases-recurrentes | 5 | entra | 1 | 0,04 | 208 |  |
| T12-B-01 | B | T12-suplencias | 1 | entra | 1 | 0,06 | 326 |  |
| T12-B-02 | B | T12-suplencias | 2 | entra | 1 | 0,04 | 329 |  |
| T12-B-03 | B | T12-suplencias | 3 | entra | 1 | 0,04 | 186 |  |
| T12-B-04 | B | T12-suplencias | 4 | entra | 1 | 0,05 | 604 |  |
| T12-B-05 | B | T12-suplencias | 5 | entra | 1 | 0,05 | 429 |  |
| T13-B-01 | B | T13-calendario | 1 | entra | 1 | 0,02 | 101 |  |
| T13-B-02 | B | T13-calendario | 2 | entra | 1 | 0,02 | 120 |  |
| T13-B-03 | B | T13-calendario | 3 | entra | 1 | 0,02 | 116 |  |
| T13-B-04 | B | T13-calendario | 4 | entra | 1 | 0,02 | 126 |  |
| T13-B-05 | B | T13-calendario | 5 | entra | 1 | 0,02 | 126 |  |
| T14-B-01 | B | T14-importar-socios | 1 | entra | 1 | 0,04 | 192 |  |
| T14-B-02 | B | T14-importar-socios | 2 | entra | 1 | 0,04 | 210 |  |
| T14-B-03 | B | T14-importar-socios | 3 | entra | 1 | 0,04 | 216 |  |
| T14-B-04 | B | T14-importar-socios | 4 | entra | 1 | 0,03 | 185 |  |
| T14-B-05 | B | T14-importar-socios | 5 | entra | 1 | 0,03 | 181 |  |
| T15-B-01 | B | T15-auditoria | 1 | entra | 1 | 0,03 | 135 |  |
| T15-B-02 | B | T15-auditoria | 2 | entra | 1 | 0,03 | 151 |  |
| T15-B-03 | B | T15-auditoria | 3 | entra | 1 | 0,03 | 127 |  |
| T15-B-04 | B | T15-auditoria | 4 | entra | 1 | 0,02 | 122 |  |
| T15-B-05 | B | T15-auditoria | 5 | entra | 0 | 0,03 | 122 |  |

Corridas de otros brazos, que no entran en esta comparación: C, D, E, H.

## Método

T pareado por story, Benjamini-Hochberg entre las seis métricas, con alfa 0,05. IC 95 % para la diferencia; 90 % para equivalencia y no inferioridad. Márgenes de equivalencia: ±10 % en las métricas de eficiencia y ±5 puntos en el éxito. El veredicto de eficiencia combina costo, tokens, pasos y duración; el éxito se informa aparte, como guarda. Todos los facts son observaciones: describen lo que se midió en estas corridas y no explican la causa.
