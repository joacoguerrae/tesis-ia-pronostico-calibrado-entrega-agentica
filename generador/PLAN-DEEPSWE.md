# Plan de la evaluación con la mitad de prueba de DeepSWE

Escrito el 29/12/2026, antes de correrla. Es el diseño que pide documentar la sección 4.7 de la tesis ("Congelamiento del diseño"). Después de ver los resultados de prueba no se cambia nada: cualquier desvío se anota al final, con fecha y motivo.

## Para qué

Medir el generador y los rivales sobre configuraciones que no se usan para ajustarlos desde que se hizo la división. Responde las tres preguntas de la tesis: cuántos facts falsos produce (PO1), si sus intervalos cubren lo que declaran (PO2) y qué efectos detecta (PO3).

**No es una prueba a ciegas.** Los primeros resultados con DeepSWE (`resultados/resumen.txt`) usaron las 70 configuraciones, incluidas estas 30, y el corte A/A equilibrado se eligió después de verlos. Se aclara siempre que se informen los resultados (sección 4.3).

## Qué se usa

- **Datos:** `trials.json` de DeepSWE v1.1, sha256 `310cb428…`.
- **Configuraciones:** las 30 de `prueba` en `division_deepswe.json`, con las 113 tareas. Las 40 de `desarrollo` solo se usan para el ensayo.
- **Generador y rivales:** los de la etiqueta `generador-congelado` (27/12/2026). Tampoco cambiaron desde entonces los scripts que calculan las medidas. `evaluacion_deepswe.py` lo comprueba antes de correr.
- **Semilla:** 2026.
- **Corridas incompletas:** se excluyen las que tuvieron error de infraestructura, que no tienen resultado. Después se usan solo las combinaciones de configuración y tarea con las cuatro repeticiones.

## Qué se calcula

Cada comparación es de 2 corridas contra 2 por tarea.

| Parte | Tareas por informe | Repeticiones |
|---|---|---|
| **A/A equilibrado, el principal** | 113 y 15 | 20 cortes por configuración |
| A/A por orden de corrida, prueba de estrés | 113 | 1 por configuración |
| Efectos inyectados en una métrica | 113 y 15 | 3 por configuración y efecto |
| Efectos opuestos en dos métricas | 113 y 15 | 3 por configuración y efecto |
| A/A equilibrado y efectos con pocas tareas, secundario | 3 y 6 | 100 cortes; 5 por efecto |

- **Efectos inyectados:** 5, 10, 20, 30 y 50 % en costo, tokens de entrada, tokens de salida, pasos y duración; 5, 10, 20 y 30 puntos en el éxito.
- **Efectos opuestos:** costo contra duración y tokens de salida contra pasos, de 10, 20, 30 y 50 %.
- **Márgenes de equivalencia:** ±10 % en las métricas continuas y ±5 puntos en el éxito.
- **Efectos iguales al margen:** en el código congelado, declarar equivalencia ante un efecto de exactamente 10 % no cuenta como error, y ante uno de exactamente 5 puntos sí. No se cambia; se aclara al informar las equivalencias falsas.
- **Sensibilidad al margen:** los facts se recalculan con márgenes de la mitad y del doble (sección 4.4). Cambia las equivalencias, no las diferencias ni la cobertura. Los veredictos no se recalculan.
- **Rivales:** diferencia de promedios, con umbral de 10 % y 5 puntos; y los tests de agentrial (Fisher y Mann-Whitney por tarea, con Benjamini-Hochberg entre todos).
- **Pocas tareas:** la tesis no las exige en esta evaluación. Se incluyen porque la demostración con Rootshift usó 3 y 6 tareas, y después de usar la mitad de prueba ya no se podrían agregar.

## Medidas y criterios

Las medidas son las de la Tabla 4.2.

**Principales,** en el A/A equilibrado, por separado con 113 y con 15 tareas:

- **Informes con algún fact falso:** el generador supera el nivel nominal si el límite inferior del intervalo queda por encima del 5 %.
- **Cobertura del IC 95 %:** es menor que la declarada si el límite superior del intervalo queda por debajo del 95 %.

"Cumple" quiere decir que los datos no muestran un incumplimiento, no que esté probado que la tasa sea menor que 5 %. Por eso se informa siempre el intervalo.

**Secundarias,** sin criterio de aprobación: equivalencias falsas, cobertura y potencia de cada efecto, menor efecto detectado en al menos el 80 % de los casos, error de la fórmula de potencia, veredictos y guarda del éxito, A/A por orden y pocas tareas. `intervalos.txt` marca también los criterios en cada efecto inyectado. Son decenas de grupos, así que alguna marca aislada puede ser azar: se informan todas y no cambian el resultado principal.

**Rivales:** se comparan con el generador en facts falsos y potencia. No declaran equivalencia ni intervalos.

**Intervalos:** bootstrap de configuraciones (2000 réplicas) más jackknife que saca el 20 % de las tareas (500 subconjuntos). En los rivales y con 3 y 6 tareas, solo el bootstrap.

## Qué se espera

Según el ensayo y los resultados con las 70 configuraciones:

- **A/A equilibrado:** se cumplen los dos criterios, con entre 2 % y 6 % de informes con algún fact falso.
- **Diferencia de promedios:** muchos más facts falsos que el generador, sobre todo con 15 tareas (más de la mitad de los informes).
- **agentrial:** ninguna diferencia, ni falsa ni verdadera, porque con dos corridas por versión no puede declararla.
- **A/A por orden de corrida:** falla los dos criterios, como hasta ahora. No es un defecto del generador: algo cambia entre las primeras y las últimas corridas.
- **Menor efecto detectado con 113 tareas:** entre 5 % y 20 % en las métricas continuas y unos 20 puntos en el éxito. Con 15 tareas, desde 20 %, y ninguno de los probados en el éxito.

## Qué no puede mostrar

- **Menos precisión que con 70 configuraciones,** porque son 30 y varias comparten modelo. El bootstrap las sortea como independientes, así que los intervalos pueden quedar algo angostos.
- **Nada sobre tareas nuevas:** las dos mitades comparten las 113 tareas. Para eso está el banco propio.
- **Efectos parejos entre tareas:** uno real varía más, así que la potencia medida es optimista.

## Cómo se corre

Desde `generador/`. Primero el ensayo, las veces que haga falta:

```
PYTHONUTF8=1 python evaluacion_deepswe.py desarrollo
```

La evaluación, una sola vez, con este plan y el script en un commit:

```
PYTHONUTF8=1 python evaluacion_deepswe.py prueba
```

El script se niega a correr la prueba si los datos no son los de la división, si el código congelado cambió, si el plan no está en un commit o si ya hay resultados. Si se corta antes de terminar, se relanza igual: con la misma semilla da lo mismo. Los resultados quedan en `resultados/deepswe_prueba/`: `resumen.txt`, `intervalos.txt`, `intervalos.csv` y `pocas_tareas.txt`.

Si aparece un error de programación después de ver los resultados, se corrige, se informan las dos versiones y se anota abajo.

## Ensayo

Hecho el 29/12/2026 con las 40 configuraciones de desarrollo, en unos 30 minutos. Los resultados están en `resultados/deepswe_desarrollo/`. Son de desarrollo, no de evaluación. El `resumen.txt` dice commit `ec9d867` porque el script todavía no estaba en un commit.

| A/A equilibrado | Informes con algún fact falso | Cobertura del IC 95 % |
|---|---|---|
| 113 tareas | 3,9 % [1,5 a 6,3] | 96,1 % [94,7 a 97,5] |
| 15 tareas | 3,0 % [0,6 a 5,4] | 95,2 % [93,7 a 96,7] |

Dos comprobaciones:

- La parte de 3 y 6 tareas da exactamente lo mismo que `resultados/pocas_tareas.txt`, calculado antes con las mismas configuraciones.
- El recálculo de `intervalos.py` coincide con `aa_deepswe.py` en los 51.600 facts.

## Desvíos

Ninguno todavía.
