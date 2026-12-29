# Plan del experimento final

Escrito el 27/12/2026, antes de la primera corrida. Después de lanzarla, este plan no se cambia: cualquier desvío se anota al final, con fecha y motivo.

## Qué se corre

`experimentos/final.json`: las 15 tareas, 6 versiones y 5 repeticiones, 450 corridas. Las versiones van intercaladas al azar dentro de cada ronda (semilla 2812).

Son cinco comparaciones contra A: B (Haiku 5.5), C (esfuerzo alto), D (tests primero), E (sin Python) y H (Haiku 4.5).

- **Claude Code:** 2.1.312, la versión fijada en `package.json`.
- **Generador:** el del tag `generador-congelado`. No se modifica hasta terminar el análisis.
- **Banco:** las tareas, los tests, las versiones y el corredor quedan como en ese mismo tag.
- **Máquina:** una sola para las 450 corridas, sin otro trabajo pesado al mismo tiempo, porque se mide la duración.
- **Costo y tiempo estimados:** unos 80 dólares (H, unos 33) y unas 15 horas.

## Decisiones tomadas

- **H se suma por su resultado.** Se eligió después de ver que fallaba 8 de 15 tareas en la exploración. Sirve para probar si la guarda detecta una caída del éxito, no como evidencia de que Haiku 4.5 sea peor en general.
- **Los permisos no cambian.** Claude Code le niega al agente comandos como `cat > archivo`. Pasa en casi todas las corridas y suma algo de costo. Se informa cuántos permisos se negaron por versión y se declara como limitación.
- **E usa la plantilla ajustada**, que no pide correr Python. Con la básica se mediría la confusión del agente al recibir una instrucción que no puede cumplir. Entonces E cambia dos cosas: el permiso y la plantilla.
- **A se comparte.** Las cinco comparaciones usan las mismas corridas de A, así que no son independientes: si A sale rara, afecta a las cinco.

## Análisis

1. Desde `generador/`, un informe por comparación, con los valores por defecto:

   ```
   python comparar.py ../banco/corridas/final --a A --b B --b C --b D --b E --b H
   ```

2. El resultado principal de cada comparación es el veredicto de eficiencia (costo, tokens, pasos y duración). El éxito se informa aparte, como guarda.
3. "Sin variación" en la guarda quiere decir que ninguna corrida falló. No es una prueba de que las versiones sean equivalentes.
4. Benjamini-Hochberg corrige entre las seis métricas de cada informe, no entre los cinco informes. Se declara.
5. No se agregan repeticiones ni tareas después de ver resultados.

## Qué se espera

| Comparación | Eficiencia | Guarda del éxito | En qué se apoya |
|---|---|---|---|
| A contra B | trade-off: baja el costo; suben los tokens, los pasos y la duración | sin variación | 11 tareas ya corridas con las dos versiones |
| A contra C | A domina: C gasta más tokens de salida, cuesta más y tarda más | sin variación | el efecto esperado de razonar más |
| A contra D | A domina: D da más pasos y cuesta más | sin variación | escribir y correr los tests antes agrega pasos |
| A contra E | E da menos pasos y tarda menos | empeora o incierto | no puede comprobar lo que hizo |
| A contra H | A domina: H es peor en todo | empeora | 15 corridas de exploración |

Lo esperado para B y H no es a ciegas, porque ya se vieron corridas suyas en estas tareas. De C, D y E solo se vio una corrida de T01 de cada una. Los resultados que no coincidan se informan igual.

## Qué se puede detectar

- **Eficiencia:** según el ruido del piloto (`NOTAS.md`), con 15 tareas y 5 repeticiones se detectan en el 80 % de los casos cambios de 7 % a 12 % en el costo y de 6 % a 13 % en la duración.
- **Guarda:** simulación con el generador, 400 repeticiones por caso, A sin fallas y las seis métricas corregidas juntas. Las otras cinco se simularon con un efecto grande, como el de H. Proporción de casos en que informa que el éxito empeora:

| Tareas en las que la versión puede fallar | Falla siempre | Falla el 70 % | Falla el 50 % | Falla el 30 % |
|---|---|---|---|---|
| 3 | 0 % | 0 % | 0 % | 0 % |
| 4 | 100 % | 68 % | 36 % | 10 % |
| 5 | 100 % | 99 % | 86 % | 46 % |
| 6 | 100 % | 100 % | 99 % | 76 % |

Con una versión que falle en tres tareas o menos, la guarda no informa la caída. Es una limitación del diseño, sobre todo para E.

## Corridas que no salen bien

- **Topes:** una corrida cortada por tiempo (20 minutos), turnos (100) o presupuesto (3 dólares) vale. Se evalúa como las demás y no se repite. Si se cortó por tiempo, no queda el resultado final de Claude Code y le faltan el costo y los tokens: se informa cuántas son.
- **Tests que no terminan en 10 minutos:** cuentan como falla.
- **Infraestructura:** se repite solo la corrida que `herramientas/revisar.py` marca para repetir: sin llamadas al modelo, o terminada por un error que no es un tope (por ejemplo, saldo agotado o caída de la API). Su carpeta se mueve a `corridas/final-descartadas/`, no se borra, y se relanza el corredor. Se informa cuántas fueron y por qué.
- **Errores del banco:** si un test de aceptación resulta estar mal, se corrige y se reevalúan todas las corridas de esa tarea, de todas las versiones, no solo la que falló. Se informan los resultados antes y después.
- **H retirada:** Haiku 4.5 es un modelo viejo. Si deja de estar disponible a mitad del experimento, se analizan las rondas completas de H y se informa.

## Mientras corre

Se puede cortar y relanzar con el mismo comando. `revisar.py` muestra el avance sin mostrar resultados. No se analizan resultados hasta que estén las 450 corridas. El corredor muestra los tests de cada corrida en la terminal, así que no se puede evitar verlos: lo que importa es no cambiar nada a partir de ellos.

## Desvíos

**29/12/2026. El generador congelado no pudo comparar A con C.** Rechazó T13-C-01 con un error de JSON. El archivo está sano: el lector (`generador/claude_code.py`, línea 22) separa las líneas con `splitlines()`, que también corta en U+2028 y U+2029, y la telemetría de esa corrida tiene esos dos caracteres dentro de un texto. Es la única de las 450 que los tiene. Después de ver los resultados se corrigió esa línea, que ahora separa solo por saltos de línea, se agregó un test y se regeneraron los cinco informes. Es el único cambio al generador desde el tag. Los de B, D, E y H dan lo mismo que con el generador del tag. En C, excluir la corrida en lugar de corregir la línea da los mismos veredictos, y ninguna métrica cambia más de medio punto.

**29/12/2026. El corredor se cayó después de la última corrida.** T12-B-05 ya tenía todos sus archivos guardados cuando Windows no dejó borrar su carpeta temporal. No afecta los datos y no se repitió nada.
