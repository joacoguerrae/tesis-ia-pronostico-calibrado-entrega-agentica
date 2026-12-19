# Comparaciones de las corridas de Rootshift

Brazos: A es Sonnet 5.5 medium, Ap es una copia de A (control A/A) y B es Haiku 5.5 medium. Son 3 reps por story y brazo.

| Carpeta | Qué compara |
|---|---|
| `rootshift-exp1` | Experimento 1: las 6 stories, 54 corridas válidas. En los Bloques 4 a 6 el GT tenía defectos, la compuerta de Rootshift dio rojo y Haiku no construyó. |
| `rootshift-exp2` | Experimento 2: los Bloques 4 a 6 repetidos con el GT corregido, 27 corridas. Se diseñó después de ver el Experimento 1 y se informa aparte. |
| `rootshift-6-stories-exploratorio` | Bloques 1 a 3 del Experimento 1 con los Bloques 4 a 6 del Experimento 2. Es un análisis secundario y exploratorio. |
| `rootshift-exp2-sensibilidad` | El Experimento 2, con `exp2-b5-checkin-B-r2` contada como éxito. No es el resultado principal. |

**La corrida `exp2-b5-checkin-B-r2`.** Mergeó y pasa 47/47 evals, pero no llegó a `done`: la dejó abierta porque su dependencia estaba `merged` y no `shipped`. El plan congelado dice que eso es éxito 0, y así cuenta en los resultados. Para la sensibilidad se le armó a mano un `outcomes.jsonl` con `done`, en una copia de la carpeta, con el inicio y el último paso de su telemetría. La corrida original no se tocó.

**Carpetas de origen que citan los informes.** `b1runs` a `b6runs` son los zips de los Bloques 1 a 6 del Experimento 1; `e2b4` a `e2b6`, los de los Bloques 4 a 6 del Experimento 2; `sens3`, la copia de la sensibilidad. Las corridas crudas no están en este repo.
