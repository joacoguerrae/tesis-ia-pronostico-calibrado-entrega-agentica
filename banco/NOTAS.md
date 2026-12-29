# Notas del banco

## Prueba ciega (3/11/2026)

Para comprobar que cada pedido alcanza para resolver su tarea, se le dio a un agente general (Claude Opus 5.5, una corrida por tarea) solo la app y el `pedido.md`. No vio los tests de aceptación ni la solución. Las cinco tareas de entonces, T01 a T05, pasaron todos sus tests ocultos en 1,5 a 3,5 minutos cada una. Eso indica que los tests no piden nada que el pedido no diga.

La prueba mostró una ambigüedad en T02. El pedido decía que no había que romper las versiones viejas de la app, pero con la paginación esas versiones reciben solo la primera página. Se aclaró en el pedido que eso está aceptado.

T06 a T08 se sumaron el 9/11 para tener tareas más grandes y alguna que dependa de un sistema externo.

## Corridas de humo (12 y 13/11/2026)

La primera corrida de T01 usó el Claude Code instalado en la máquina, la versión 2.1.258. Pasó los 11 tests en 46 segundos y costó 0,32 dólares. La telemetría y las trazas llegaron completas. Aparecieron dos problemas:

- Al agente le negaron un comando de Python con heredoc, entendió que tenía prohibida toda la terminal y no corrió los tests. La plantilla ahora dice qué comandos puede usar.
- Esa versión no reconoce el modelo Sonnet 5.5 y su estimación de costo no es confiable. El banco pasó a usar su propia versión fija, la 2.1.312, la misma que usa Rootshift en el laboratorio.

La segunda corrida, ya con los dos cambios, corrió los tests, pasó los 11 en 36 segundos y costó 0,09 dólares.

Las dos quedaron en `corridas/humo-2.1.258/` y `corridas/humo/`.

## Piloto (13/11/2026)

Se corrieron las 8 tareas 6 veces cada una con la versión A: Claude Code 2.1.312 con Sonnet 5.5. El resumen completo está en `generador/resultados/piloto_piloto-8-tareas.txt`.

Las 48 corridas terminaron bien, con telemetría y trazas, y ninguna llegó a un tope ni tocó el banco. Costaron 6,23 dólares en total. T01 a T05 rondan los 0,09 dólares y los 35 segundos por corrida, y T06 a T08, entre 0,15 y 0,23 dólares y entre 1 y 1,5 minutos.

Las 8 tareas se resolvieron en todas las corridas. Con este agente, el éxito no distingue versiones, y hacen falta tareas más difíciles para que lo haga.

El ruido entre corridas de una misma tarea es menor que en DeepSWE en todas las métricas continuas:

| Métrica | Banco | DeepSWE (mediana) |
|---|---|---|
| Costo | 0,107 | 0,203 |
| Tokens de entrada | 0,220 | 0,268 |
| Tokens de salida | 0,117 | 0,138 |
| Pasos | 0,148 | 0,173 |
| Duración | 0,094 | 0,232 |

Son desvíos en escala logarítmica. Con 15 tareas y 5 corridas por versión (150 corridas, unos 19 dólares por comparación), el generador detectaría en el 80 % de los casos cambios de 7 % a 12 % en el costo y de 6 % a 13 % en la duración. El rango va de un efecto parejo entre tareas a uno que varía entre tareas como en DeepSWE.

## Tareas difíciles: T09 a T11 (14/11/2026)

En la comparación `a-vs-b-haiku` (Sonnet 5.5 contra Haiku 5.5), las 80 corridas resolvieron sus tareas. Ni siquiera T07, la más larga, distingue versiones. Agregar reglas al pedido no alcanza, así que cada tarea nueva prueba un tipo de dificultad distinto:

- **T09, diagnóstico.** El pedido son reportes de socios, no una especificación, y el bug está plantado en `tareas/T09/inicial/`. Hay dos defectos que se combinan: el panel nuevo guarda la hora con desfase y `a_fecha` le pisa la zona. Arreglar uno solo, o no migrar las clases ya guardadas, deja tests en rojo (comprobado con tres arreglos a medias: fallan entre 4 y 8 de los 13 tests).
- **T10, concurrencia.** Pedidos simultáneos con hilos y con 4 procesos separados (`aceptacion/proceso_que_reserva.py`). Un candado de `threading` pasa los tests de hilos pero falla los de procesos: 10 de 10 veces, gracias a que los pedidos salen en 5 olas. La solución de referencia pasó 50 de 50 evaluaciones y la base falló 8 de 8.
- **T11, calendario.** Series semanales con días de cierre, cambios de una clase en adelante y cancelaciones. Incluye una base de producción sin las columnas nuevas.

Para que una tarea arranque de una app distinta de la base, el corredor y `verificar.py` aplican `tareas/Txx/inicial/` encima de `app/`.

Falta la prueba ciega de estas tres tareas y medir su dificultad con `experimentos/calibracion-t09-t11.json` (5 corridas de A por tarea).

## Versiones C, D y E (26/12/2026)

Se agregaron tres versiones, cada una con un cambio respecto de A: C usa esfuerzo de razonamiento alto, D pide escribir los tests antes de implementar y E no tiene permiso para ejecutar Python.

E cambia los permisos y también la plantilla. Con la básica, el pedido le diría al agente que corra Python aunque lo tiene negado. En la corrida de humo del 12/11, un agente al que le negaron un comando entendió que tenía prohibida toda la terminal, así que se mediría esa confusión y no el efecto de quitar la herramienta. `plantillas/sin-python.md` no pide correr la suite ni terminar con los tests en verde, porque el agente no puede comprobarlo. Falta confirmar esta decisión con el equipo.

Se probaron con `experimentos/prueba-versiones.json` y el Claude Code falso: cada corrida recibió la bandera de esfuerzo, los permisos y el prompt de su versión. La versión fijada de Claude Code, la 2.1.312, acepta `--effort high`. Todavía no se corrieron con el agente real.

## Tareas T12 a T15 (26/12/2026)

En la calibración de T09 a T11, A y B pasaron las 30 corridas. Con las del piloto y las de `a-vs-b-haiku`, ninguna de las 11 tareas distingue versiones por el éxito. Las cuatro nuevas prueban tipos de dificultad que el banco no tenía, en los que el agente puede creer que terminó sin haber terminado:

- **T12, optimización.** Hay que cubrir la mayor cantidad posible de clases. Los tests calculan el máximo por su cuenta y lo comparan, en casos armados a mano y en 30 al azar.
- **T13, norma externa.** El archivo tiene que cumplir la RFC 5545 y el pedido no repite sus detalles. Los tests traen un lector estricto que solo exige lo obligatorio.
- **T14, inferir el formato.** El pedido no describe el formato de los archivos: está en tres ejemplos con su resultado. `particularidades.md` dice dónde aparece cada cosa que se prueba.
- **T15, exhaustividad.** Hay 11 problemas de seguridad plantados y el informe cuenta 3. `hallazgos.md` los lista. El módulo de recepción quedó en unas 250 líneas, más otras 150 en `db.py`.

Comprobaciones, sin el agente real:

| Tarea | Tests | Referencia, 20 evaluaciones | Soluciones a medias (tests que pasan) | Prueba ciega |
|---|---|---|---|---|
| T12 | 71 | 20 | `voraz-por-inicio` 64, `voraz-menos-candidatos` 69, `semana-en-utc` 57 | pasa 71 |
| T13 | 47 | 20 | `pliegue-por-caracteres` 30, `sin-escapar` 39, `solo-lf` 4 | pasa 47 |
| T14 | 96 | 20 | `solo-utf8` 84, `partir-por-punto-y-coma` 49, `total-como-socio` 15 | pasa 96 |
| T15 | 56 | 20 | `solo-lo-informado` 28, `lista-negra` 40, `orden-sin-lista-de-columnas` 50 | pasa 56 |

`verificar.py` pasa en las 15 tareas. El corredor también funciona con las cuatro nuevas y el Claude Code falso (`experimentos/prueba-t12-t15.json`).

La prueba ciega la hizo Claude Opus 5.6, una corrida por tarea, con la app y el pedido en una carpeta aparte. Los agentes declararon no haber leído nada más. Al arrancar vieron los títulos de los commits del repo, que no dicen nada de las soluciones. Muestra que los pedidos alcanzan. También es una señal de que las tareas pueden ser fáciles: las cuatro salieron al primer intento, en 1 a 2 minutos. No mide la dificultad para A, que usa otro modelo.

La calibración con A está en la entrada siguiente.

## Calibración de T12 a T15 (27/12/2026)

20 corridas de A (Sonnet 5.5, Claude Code 2.1.312), 5 por tarea. Pasaron todas:

| Tarea | Éxitos | Costo mediano (USD) | Duración mediana (s) | Turnos, mediana | Coef. de variación del costo |
|---|---|---|---|---|---|
| T12 | 5 de 5 | 0,172 | 72,5 | 14 | 11 % |
| T13 | 5 de 5 | 0,122 | 52,6 | 13 | 9 % |
| T14 | 5 de 5 | 0,164 | 74,2 | 18 | 8 % |
| T15 | 5 de 5 | 0,194 | 70,8 | 24 | 5 % |

Costo total: 3,29 dólares, según la estimación de Claude Code. Ninguna corrida tocó el banco ni terminó con error.

**Regla de decisión, cambiada el 27/12/2026 a las 9:32.** Las tareas con 4 o 5 éxitos quedan como están; con 2 o 3 quedan, anotando que agregan ruido a la guarda; con 0 o 1 se hacen más fáciles. La regla anterior dejaba las de 1 a 4 éxitos y hacía más difíciles las de 5. El motivo es que el éxito es una métrica de guarda: A tiene que tener lugar para bajar, y las tareas que resuelve a medias dejan la guarda en "incierto". El cambio se decidió con la calibración en marcha: ya habían terminado al menos dos corridas, pero no se habían analizado. Con la regla anterior, las cuatro tareas se habrían hecho más difíciles.

**Decisión:** las cuatro quedan como están. Son 15 tareas y A las resuelve siempre.

**Qué implica.**

- El éxito no distingue versiones en este banco hasta ahora: Haiku 5.5 también resolvió las 11 primeras. No sabemos si una versión peor falla T12 a T15, porque solo se corrieron con A.
- Si las dos versiones resuelven todo, la guarda informa "sin variación", que no es lo mismo que equivalencia. Detecta caídas grandes, no chicas.
- La comparación principal es la de eficiencia. El costo varía poco entre repeticiones de una misma tarea.

**Permisos negados.** En las 20 corridas se negó al menos un comando. Casi todos escribían archivos desde la terminal (`cat > archivo`) o encadenaban varios comandos para leer los ejemplos de T14. Los agentes se recuperaron, pero esos intentos suman algo de costo y pueden pesar distinto en cada versión, sobre todo en E, que cambia los permisos.

Estas corridas no entran en los experimentos finales.

## Límite de tiempo al evaluar y orden de las disciplinas en T12 (27/12/2026)

Dos cambios hechos con la exploración de F, G y H a medio correr (`experimentos/exploracion-f-g-h.json`, 9 de 12 corridas), después de ver sus resultados.

**`evaluar.py`.** Si los tests de aceptación no terminan en 600 segundos, la solución cuenta como fallida, con 0 tests y el motivo en `salida`. El límite ya existía, pero al superarlo se cortaba el corredor entero. Pasó con T12-H-01: su reparto de suplencias prueba todas las combinaciones. Los 0 tests no son una medida de cuánto resolvió: con cada test por separado y 20 segundos de tope, 37 pasan, 8 fallan y 26 no terminan.

**Test de T12.** `test_registra_reemplaza_y_devuelve_un_instructor` exigía que las disciplinas volvieran en el orden en que se mandaron, y el pedido no lo dice. Ahora acepta cualquier orden. La calibración de A sigue valiendo, porque pasó la versión más estricta. `verificar.py` pasa en las 15 tareas.

**Corridas afectadas.** Las dos llevan una nota en sus archivos:

- T12-G-01 se reevaluó a partir de `cambios.patch`: pasó de 70 a 71 de 71.
- T12-H-01 no se repitió, para no volver a sortear una corrida que salió mal. Se evaluó sobre una copia del repo que dejó el agente. `corrida.json` se reconstruyó con los archivos guardados: la duración es una estimación, y no quedaron registrados `fin` ni `codigo_salida`.

## Exploración de F, G y H (27/12/2026)

12 corridas en T12 a T15, una por tarea y versión: F es Sonnet 5.5 con esfuerzo bajo, G es Haiku 5.5 con esfuerzo bajo y H es Haiku 4.5. Costaron 3,12 dólares. Todas terminaron solas y ninguna tocó el banco. Cada celda dice tests pasados, costo en dólares y duración en segundos:

| Tarea | A, mediana de 5 | F | G | H |
|---|---|---|---|---|
| T12 | 71/71; 0,172; 73 | 71/71; 0,188; 77 | 71/71; 0,024; 134 | falla, los tests no terminan; 0,575; 407 (estimada) |
| T13 | 47/47; 0,122; 53 | 47/47; 0,120; 52 | 47/47; 0,016; 96 | falla, 4/47; 0,611; 416 |
| T14 | 96/96; 0,164; 74 | 96/96; 0,152; 63 | 96/96; 0,021; 116 | falla, 71/96; 0,804; 658 |
| T15 | 56/56; 0,194; 71 | 56/56; 0,178; 62 | 56/56; 0,020; 102 | falla, 55/56; 0,411; 230 |
| Costo respecto de A (media geométrica) | | 0,98 | 0,12 | 3,6 |
| Duración respecto de A (media geométrica) | | 0,94 | 1,7 | 6,0 |

- **F casi no se distingue de A.** En costo, tres de las cuatro corridas caen dentro del rango de las cinco de A, y la de T14 queda apenas por debajo.
- **G resuelve todo, mucho más barata y más lenta.** Se repite en las cuatro tareas.
- **H falla las cuatro.** Es la primera versión que baja el éxito. En las cuatro el agente cerró dando la tarea por resuelta. En T14 dijo que cumplía todo sin haber podido correr los tests.
- **T15-H-01** arregló 10 de los 11 problemas plantados. Le faltó el 6: el mensaje de otro socio se puede leer pasando por una consulta propia. Su test prueba solo el camino por la consulta ajena.

Es una corrida por tarea, así que sirve para elegir versiones y no para estimar tasas. H se eligió como candidata después de ver que falla: los experimentos finales necesitan corridas nuevas, y hay que contarlo así.

## H en T01 a T11 (27/12/2026)

11 corridas de H (Haiku 4.5), una por tarea, con `experimentos/exploracion-h-t01-t11.json`. Costaron 4,28 dólares. Todas terminaron solas y ninguna tocó el banco. Respecto de la mediana de A, H costó 3,0 veces más y tardó 5,9 veces más (medias geométricas).

Pasó T01, T02, T03, T04, T08 y T10. La evaluación original marcó cinco fallas. Se reprodujeron en copias para ver si el error era de H o de los tests:

| Tarea | Tests | Causa | ¿Falla real? |
|---|---|---|---|
| T05 | 10/11 | Manda el recordatorio a una clase que empieza en ese mismo instante. La regla 2 dice "después de la hora actual" | sí |
| T06 | 13/16 | Si saltea a un socio sin créditos, el lugar no pasa al siguiente (regla 11) | sí |
| T07 | 15/16 | El webhook no le guarda el pago a la compra que había quedado sin pago (regla 7) | sí |
| T09 | 9/13, corregido a 13/13 | El test armaba mal la base vieja | **no, error del banco** |
| T11 | 36/37 | No agrega las columnas nuevas a la base de producción y `GET /clases` da error | sí |

**T06.** Los otros dos tests que caen se deben a que dos socios anotados con la misma hora comparten la posición. Los tests usan un reloj fijo, y la app guarda la hora sin fracciones de segundo, así que en la práctica pasa si se anotan en el mismo segundo.

**T09.** `base_vieja` creaba la base con `db.inicializar()` del código nuevo y después cargaba las clases viejas. La migración de H corre una sola vez, así que se gastaba con la tabla vacía. En producción la base ya existe cuando arranca la versión nueva: probada así, la solución de H migra bien. Ahora el test arma la base con el esquema viejo, sin usar el código de la solución. El cambio se hizo después de ver el resultado de H. Con el test corregido pasan 13 de 13 H, la solución de referencia y las 10 corridas de calibración de A y B. La app sin arreglar y la solución de H sin su migración fallan. T09-H-01 se reevaluó desde `cambios.patch` y lleva una nota con el resultado original.

**En las 15 tareas, H tiene 8 fallas reales:** T05, T06, T07 y T11 a T15. Es una corrida por tarea, así que no dice si falla siempre en esas ocho.

## Experimento final (28 y 29/12/2026)

450 corridas según `PLAN-FINAL.md`: 15 tareas, 6 versiones y 5 repeticiones. Tardaron 17 horas y costaron 84,73 dólares. Todas terminaron solas, con Claude Code 2.1.312. Ninguna se cortó por un tope, ninguna se repitió y ninguna tocó el banco.

Cambio de A a cada versión, con IC 95 %:

| Métrica | B (Haiku 5.5) | C (esfuerzo alto) | D (tests primero) | E (sin Python) | H (Haiku 4.5) |
|---|---|---|---|---|---|
| Costo | -86 % (-88 a -84) | +44 % (+35 a +55) | +12 % (+7 a +17) | +10 % (+6 a +14) | +199 % (+157 a +248) |
| Tokens de entrada | +268 % (+205 a +343) | +69 % (+51 a +89) | +29 % (+16 a +43) | no concluyente (-16 a +3) | +1587 % (+1259 a +1995) |
| Tokens de salida | +174 % (+132 a +222) | +50 % (+39 a +61) | +7 % (+4 a +11) | +15 % (+11 a +19) | +315 % (+257 a +381) |
| Pasos | +84 % (+66 a +104) | +35 % (+26 a +45) | +13 % (+6 a +21) | no concluyente (-12 a +0) | +567 % (+498 a +644) |
| Duración | +92 % (+59 a +130) | +49 % (+38 a +61) | +11 % (+6 a +17) | equivalente (IC 90 %: +0 a +7) | +469 % (+397 a +550) |
| **Eficiencia** | trade-off | A domina | A domina | sin conclusión | A domina |
| Corridas resueltas (A: 75 de 75) | 74 | 75 | 75 | 75 | 43 |
| **Guarda del éxito** | equivalente | sin variación | sin variación | sin variación | empeora 42,7 puntos (-68,8 a -16,6) |

Los informes están en `generador/resultados/comparaciones/final/`. Con el generador del tag, el de C decía "No se comparó" por un error del lector. Se corrigió esa línea y se regeneraron los cinco, como explican los desvíos del plan. Los de B, D, E y H dan lo mismo que con el generador del tag. En C, excluir T13-C-01 en lugar de corregir la línea da los mismos veredictos, y ninguna métrica cambia más de medio punto.

**Contra lo esperado**

- **C, D y H:** salieron como se esperaba, en eficiencia y en la guarda.
- **B:** la eficiencia salió como se esperaba. La guarda dio equivalente y no "sin variación", porque falló una corrida.
- **E: no se cumplió ninguna de las dos.** Se esperaba que diera menos pasos y tardara menos, y que el éxito empeorara o quedara incierto. Tardó lo mismo, costó 10 % más y resolvió las 75. La restricción funcionó: ninguna corrida de E ejecutó Python. Con estas tareas, el modelo no necesitó correr los tests para acertar.

**Fallas**

- **B, 1 de 75:** T15-B-05 (55/56). Al arreglar la inyección SQL, la exportación pasó a rechazar los números con espacios (`1, 2, 3`), que la app original aceptaba. El pedido dice que lo que ve cada uno no cambia, pero los espacios no están documentados, así que la falla es discutible. Si se cuenta como éxito, la guarda de B pasa a "sin variación" y la eficiencia no cambia.
- **H, 32 de 75:** todas las repeticiones de T11 a T15, 4 de T07, 2 de T06 y 1 de T08. T05, que había fallado en la exploración, esta vez pasó las 5.
- **T12-H-04:** los tests no terminaron en 10 minutos y cuenta como falla, según el plan.
- **Revisión:** se rehicieron 21 de las 33 fallas en copias y todas dieron la misma cantidad de tests. No apareció ningún error del banco. Las otras 12, de T12 a T14 con H, no se revisaron una por una.

**Permisos negados** (total, y corridas con al menos uno de 75):

| | A | B | C | D | E | H |
|---|---|---|---|---|---|---|
| Permisos negados | 86 | 70 | 79 | 82 | 82 | 238 |
| Corridas | 73 | 60 | 72 | 75 | 72 | 73 |

**Límites**

- A resolvió las 75, igual que C, D y E: el banco es fácil para Sonnet 5.5. No distingue el éxito entre esas versiones, y "sin variación" no prueba que sean equivalentes.
- Las cinco comparaciones comparten las corridas de A, y la corrección por comparaciones múltiples es dentro de cada informe.
- H se eligió después de ver que fallaba. Muestra que la guarda detecta una caída grande, no cuánto peor es Haiku 4.5 en general.
