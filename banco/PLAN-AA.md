# Plan del A/A del banco

Escrito el 29/12/2026, antes de la primera corrida. Después de lanzarla, este plan no se cambia: cualquier desvío se anota al final, con fecha y motivo.

## Para qué

En un A/A se compara una versión con ella misma: todo fact de diferencia es falso. Sirve para ver si el generador se comporta con las corridas del banco como con las de DeepSWE, y para medir qué efectos detecta con 15 tareas y 5 corridas por versión, el diseño del experimento final. Es lo que prevé la sección 4.6 de la tesis.

## Qué se corre

`experimentos/aa-banco.json`: la versión A, las 15 tareas y 10 repeticiones, 150 corridas. En cada ronda van las 15 tareas en orden al azar (semilla 2912).

- **Claude Code:** 2.1.312, la versión fijada en `package.json`.
- **Banco:** las tareas, los tests, la versión A, la app y el corredor son los del tag `generador-congelado`, iguales a los del experimento final.
- **Generador:** el del commit `d3f79db`, que es el del tag más la corrección del lector. No se modifica hasta terminar el análisis.
- **Máquina:** la misma del experimento final, sin otro trabajo pesado al mismo tiempo, porque se mide la duración.
- **Costo y tiempo estimados:** unos 21 dólares y unas 3 horas, según lo que costó y tardó A en el experimento final.

Las 10 corridas son nuevas. Las 5 de A del experimento final no se mezclan con estas.

## Análisis

Desde `generador/`, con las 150 corridas terminadas:

```
PYTHONUTF8=1 python aa_banco_final.py ../banco/corridas/aa-banco
```

Tarda unos 6 minutos. El script se niega a analizar si falta alguna corrida, si alguna usó otro modelo o si alguna tocó el banco. Hace cinco cosas, siempre con 5 corridas contra 5 en cada tarea:

1. **Corte fijo:** las rondas impares contra las pares. Es un solo informe y se muestra entero.
2. **Corte equilibrado, el principal:** de cada par de rondas seguidas, una corrida al azar va a cada grupo. Se repite 1000 veces. Se informan la proporción de informes con algún fact falso, la cobertura del IC 95 % y los veredictos falsos, para el generador y los dos rivales.
3. **Corte temporal, prueba de estrés:** las rondas 1 a 5 contra las 6 a 10, y la pendiente por ronda de cada métrica. Se informa aparte y no cuenta para el criterio.
4. **Efectos plantados:** sobre el corte equilibrado, 5, 10, 20, 30 y 50 % en las métricas continuas y 5, 10, 20 y 30 puntos en el éxito, con 200 cortes por efecto. Se informan la potencia, la que predice la fórmula, la cobertura, las equivalencias falsas y el menor efecto que se detecta en al menos el 80 % de los cortes.
5. **Efectos opuestos:** B mejora una métrica y empeora otra en la misma proporción. El veredicto correcto es trade-off.

La sección 4.7 prevé 20 cortes por configuración y 3 por efecto. Acá hay una sola configuración, así que se usan más cortes para que el resultado no dependa del sorteo.

**Intervalos.** Un jackknife que saca al azar 3 de las 15 tareas (el 20 %), 500 veces, como prevé la sección 4.7 para el banco.

**Criterios,** los de la sección 4.7:

- el generador supera el nivel nominal si el límite inferior del intervalo de los informes con algún fact falso queda por encima del 5 %;
- cubre menos de lo declarado si el límite superior de la cobertura queda por debajo del 95 %.

La cobertura se calcula solo con las cinco métricas continuas. Si el éxito no varía, su intervalo es de 0 a 0 y siempre cubre: sumarlo la inflaría.

## Qué se espera

- **Corte equilibrado:** entre 1 % y 6 % de informes con algún fact falso. Es el rango que da la simulación con ruido real del banco para 15 tareas y 10 corridas (`generador/resultados/aa_banco.txt`), con cortes al azar.
- **Corte fijo:** ningún fact falso. Si aparece uno, se informa: pasa en unos 3 de cada 100 informes aunque todo funcione bien.
- **Corte temporal:** sin diferencias. En el A/A de desarrollo no las hubo, pero una pendiente por ronda dio p < 0,05 en cuatro métricas, así que es lo menos seguro.
- **Éxito:** 150 de 150, porque A resolvió las 75 del experimento final. La guarda daría "sin variación".
- **Potencia:** con el ruido del piloto, se detecta un 10 % en el costo y la duración, pero no un 5 %.

## Qué no puede mostrar

- **No da una tasa precisa de facts falsos.** Los 1000 cortes reparten las mismas 150 corridas de una sola versión, así que no son 1000 experimentos. La medida principal sigue siendo la de DeepSWE, con 70 configuraciones.
- **El corte equilibrado no puede ver una deriva en el tiempo,** porque reparte cada momento entre los dos grupos. Para eso está el corte temporal.
- **El efecto plantado es parejo entre tareas.** Uno real varía de una tarea a otra, así que la potencia medida es optimista.
- **Solo se prueba con el ruido de A.** Las otras versiones pueden tener más.
- **Cada ronda dura menos que en el experimento final:** 15 corridas en lugar de 90. Las corridas de una misma tarea quedan más cerca en el tiempo y pueden aprovechar más la caché.

## Corridas que no salen bien

Las mismas reglas de `PLAN-FINAL.md`:

- **Topes:** una corrida cortada por tiempo, turnos o presupuesto vale y no se repite.
- **Tests que no terminan en 10 minutos:** cuentan como falla.
- **Infraestructura:** se repite solo la corrida que `herramientas/revisar.py` marca para repetir. Su carpeta se mueve a `corridas/aa-banco-descartadas/`, no se borra, y se relanza el corredor. Se informa cuántas fueron y por qué.
- **Errores del banco:** si un test de aceptación resulta estar mal, se corrige y se reevalúan todas las corridas de esa tarea.

No se agregan corridas después de ver resultados.

## Cómo correrlo

Desde `banco/`, en PowerShell, con `ANTHROPIC_API_KEY` ya cargada en esa ventana:

```
.venv\Scripts\python.exe herramientas\corredor.py experimentos\aa-banco.json
```

Si se corta, se relanza con el mismo comando y sigue desde donde quedó. En el experimento final el corredor se cayó una vez porque Windows no lo dejó borrar una carpeta temporal: la corrida ya estaba guardada y alcanza con relanzarlo. Para ver el avance sin ver resultados:

```
.venv\Scripts\python.exe herramientas\revisar.py corridas\aa-banco
```

## Desvíos

Ninguno todavía.
