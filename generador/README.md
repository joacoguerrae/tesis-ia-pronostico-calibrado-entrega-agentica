# Generador de facts

Compara dos versiones de un agente a partir de corridas repetidas sobre las mismas tareas. Devuelve un fact por métrica: éxito, costo, tokens de entrada y de salida, pasos y duración. Cada fact trae su estado (diferencia, equivalencia o no concluyente), su intervalo y un texto armado con plantillas. Los facts de eficiencia (costo, tokens, pasos y duración) se combinan en un veredicto: una versión domina a la otra, hay un trade-off, son equivalentes o no hay conclusión. El éxito se informa aparte, como guarda.

La validación usa los datos públicos de DeepSWE. Las corridas del banco propio (`../banco`) se leen con `claude_code.py`.

## Archivos

| Archivo | Qué hace |
|---|---|
| `formato.py` | Formato común: una fila por corrida, con versión, tarea, repetición y las seis métricas. |
| `generador.py` | Compara dos versiones y devuelve los facts y el veredicto. |
| `deepswe.py` | Pasa el `trials.json` de DeepSWE al formato común. |
| `claude_code.py` | Pasa las corridas del banco al formato común, con una tabla por llamada al modelo y otra por uso de herramienta. |
| `rivales.py` | Diferencia de medias y tests de agentrial, los dos métodos contra los que se compara el generador, y la calificación de las plataformas (mejora, regresión, trade-off o empate), rival del veredicto. |
| `aa_deepswe.py` | Comparaciones A/A y efectos plantados sobre DeepSWE, con el generador y los rivales. |
| `division_deepswe.py` | Divide las configuraciones de DeepSWE en desarrollo y prueba, por modelo y proveedor. El sorteo se hace una sola vez y queda en `division_deepswe.json`. |
| `aa_pocas_tareas.py` | Las mismas pruebas de `aa_deepswe.py` con 3 y 6 tareas por informe, solo con las configuraciones de desarrollo. |
| `evaluacion_deepswe.py` | La evaluación con una mitad de DeepSWE, según `PLAN-DEEPSWE.md`: `desarrollo` para el ensayo y `prueba` para la evaluación, que corre una sola vez. |
| `intervalos.py` | Intervalos del 95 % de cada medida de evaluación, contra los criterios del capítulo 4. |
| `potencia.py` | Potencia del test y menor efecto detectable. |
| `tamano.py` | Valida la fórmula de potencia y calcula cuántas tareas y corridas hacen falta. |
| `potencia_exito.py` | Menor efecto detectable en el éxito y cuántas tareas con éxito intermedio hacen falta. |
| `aa_banco.py` | A/A del banco simulado con el ruido real de sus corridas: precisión, deriva, cortes y pendiente por ronda. |
| `aa_banco_final.py` | A/A y efectos plantados con las 150 corridas nuevas de A en el banco, según `../banco/PLAN-AA.md`. |
| `variabilidad.py` | Reparte la variabilidad de las corridas del banco entre tareas, interacción y repetición (sección 4.7). |
| `sensibilidad_banco.py` | Repite las comparaciones del experimento final con el costo sin el descuento de caché y con márgenes de la mitad y del doble. |
| `piloto.py` | Resume el piloto del banco: controles, dificultad, costo, ruido y presupuesto de cada diseño. |
| `rootshift.py` | Pasa las corridas de Rootshift (una story entregada por corrida: ledger, reportes de la eval y stream de Claude Code) al formato común. Lee las dos disposiciones de carpeta: la del piloto (ledger en la raíz) y la del harness v5.2 (`ledger/` y `post-eval/`). |
| `piloto_rootshift.py` | Resume un piloto de Rootshift: controles, ruido entre repeticiones y presupuesto de cada diseño. |
| `comparar.py` | Compara dos brazos de un experimento (por ejemplo A contra A', el control A/A, y A contra B) y escribe el informe en markdown y JSON, con los controles del diseño. Lee corridas de Rootshift y del banco. |
| `tests/` | Propiedades que el generador cumple por construcción. |

## Cómo correrlo

Con Python 3.11:

```
pip install -r requirements.txt
python -m pytest
```

Los datos de DeepSWE no están en el repositorio: no tienen una licencia explícita, y sus autores piden que no aparezcan en corpus de entrenamiento. Hay que bajar `https://deepswe.datacurve.ai/artifacts/v1.1/trials.json` (51 MB) a `datos/deepswe/trials.json`. El archivo cambia sin cambiar de versión. El que se usó tiene sha256 `310cb428fe8914cff21b8edcb0b17256884efca55666bd6d6646d223c77d2ce6`, y con otro los números pueden cambiar.

```
python aa_deepswe.py   # unos 13 minutos
PYTHONUTF8=1 python aa_pocas_tareas.py   # unos 28 minutos
PYTHONUTF8=1 python evaluacion_deepswe.py desarrollo
python tamano.py
python intervalos.py
python piloto.py ../banco/corridas/piloto-8-tareas
python potencia_exito.py
PYTHONUTF8=1 python aa_banco.py   # unos 2 minutos
```

`division_deepswe.py` no hace falta correrlo: la división ya está en el repositorio y el script no la pisa.

Para comparar los brazos de un experimento, con una subcarpeta por corrida:

```
python comparar.py <carpeta> --a A --b "A'" --b B --salida <informes>
python comparar.py ../banco/corridas/a-vs-b-haiku --a A --b B
python comparar.py ../banco/corridas/calibracion-t09-t11 ../banco/corridas/calibracion-t09-t11-b --a A --b B
```

Lee las corridas de Rootshift (con el brazo anotado en `run-start.json`) y las del banco (con el brazo en el campo `version` de `corrida.json`), y reconoce el formato de cada una. Se pueden pasar varias carpetas, por ejemplo cuando los brazos corrieron en tandas aparte. Cada `--b` es un informe contra `--a`. Sin `--salida`, los informes van a `resultados/comparaciones/<carpeta>/`, nunca a la carpeta de las corridas. El campo del brazo se cambia con `--campo-brazo` y el de la base con `--campo-base` (por defecto `base`). Una corrida que no corrió queda afuera y se lista, igual que las que el harness v5.2 marca en `provenance.json` con `status` "no-corrió" o "cortada por cuota", o con `excluded_from_comparisons` (una que corrió y falló las evals entra con éxito 0; una que terminó sin cerrar la entrega entra con éxito 0 y sin métricas de eficiencia, y el informe lo avisa; y un "reintento-infra" entra en lugar de la rep que se cayó); una con error (por ejemplo, un `status` desconocido o una rep que entra junto con la que reemplaza), sin brazo o con un subagente en otro modelo frena el informe (el comando devuelve 2) hasta que se arregle o se excluya con `--excluir corrida=motivo`, y el motivo queda escrito. Los controles de entorno, pin, base, reps, orden intercalado y costo (y, en el banco, mismo experimento y ninguna corrida que tocó el banco) salen en el informe como ok, NO, sin dato o no aplica, y no frenan.

Todos usan una semilla fija. Los resúmenes quedan en `resultados/`. Las tablas por informe (`aa.csv`, `plantados.csv`, `veredictos.csv`, `diferencias.npz`) pesan decenas de MB y no se suben: las regenera `aa_deepswe.py`.

## Método

La comparación es pareada por tarea. Cada métrica se promedia por tarea y versión, y la diferencia se calcula dentro de cada tarea. Las métricas positivas van en escala logarítmica, así que el efecto es un cambio relativo (el cociente de las medias geométricas). El éxito se compara en puntos.

Hay diferencia cuando el test t pareado rechaza después de corregir por Benjamini-Hochberg entre las seis métricas (q < 0,05). Hay equivalencia cuando no hay diferencia y el IC 90 % cae dentro del margen: ±10 % en las métricas continuas y ±5 puntos en el éxito. Si se cumplen las dos condiciones, gana la diferencia. Si en el éxito todas las corridas de las dos versiones dan lo mismo (todas resueltas o ninguna), no hay variación para estimar el intervalo y el fact queda no concluyente. Los intervalos no se ajustan por multiplicidad.

### Veredicto

El veredicto tiene dos partes, según los roles de las métricas de la sección 2.3: la eficiencia, que se busca mejorar, y el éxito, que funciona como guarda.

**Eficiencia.** En el costo, los tokens, los pasos y la duración conviene bajar. Con los facts, cada una de esas métricas de B frente a A es:

- mejor o peor, si hay diferencia en la dirección buena o en la mala;
- no peor, si no hay diferencia y el límite del IC 90 % del lado malo queda dentro del margen (no inferioridad);
- no mejor, lo mismo del lado bueno.

El veredicto es trade-off si hay métricas mejores y peores; B domina si alguna es mejor y todas las demás son mejores o no peores; A domina, al revés; equivalentes si todas son equivalencias; y sin conclusión en cualquier otro caso.

**Guarda del éxito.** El éxito no entra en la eficiencia. Se informa aparte con su margen de 5 puntos: mejora, empeora, equivalente, no empeora, no mejora, sin variación (todas las corridas resolvieron, o ninguna) o incierto. Así la duda sobre el éxito queda escrita, pero no bloquea lo que se sabe de la eficiencia. Con el éxito dentro de la dominancia, en DeepSWE casi no aparecían dominancias: con 113 tareas el éxito no alcanza la precisión para descartar cambios de 5 puntos. "Domina en eficiencia" no es "es mejor": si la guarda no descarta que el éxito haya bajado, la elección queda para quien decide.

El veredicto es una función de los facts: no agrega tests. Cada veredicto afirma algo sobre cada métrica de eficiencia (la dirección en las mejores y peores, el margen en las demás), y es falso si alguna de esas afirmaciones lo es. La guarda es falsa si su estado contradice el efecto real en el éxito. Sin un fact de diferencia no hay dominancia ni trade-off, así que en una A/A los veredictos falsos no superan a los informes con algún fact falso.

El rival es la calificación que hacen plataformas como Braintrust: una métrica de eficiencia cuyo promedio cambia más que el margen es una mejora o una regresión, y la comparación se califica con la misma regla. "Sin cambio" cuenta como no peor, no mejor e igual, así que la única diferencia con el generador es la estadística.

### Validación con DeepSWE

En las comparaciones A/A, las cuatro corridas de cada tarea se parten dos contra dos. En el corte principal, cada mitad lleva una de las dos primeras corridas y una de las dos últimas. El corte por orden de corrida, primeras contra últimas, se informa aparte como prueba de estrés.

En los efectos plantados, las métricas continuas de la mitad B se multiplican por un factor de 1,05 a 1,50, así que el efecto real es exacto. En los pasos no se redondea. En el éxito se convierten al azar éxitos en fallas, o al revés, con la probabilidad que produce un cambio de 5 a 30 puntos. Esa probabilidad sale de la tasa observada, así que ahí el efecto real es aproximado: su error típico es de 2,7 % del efecto con 113 tareas y de 7,1 % con 15.

Para el veredicto, con un efecto plantado en una métrica de eficiencia el correcto es una dominancia, y con uno en el éxito la guarda tiene que informarlo como mejora o empeora. Además se plantan efectos opuestos en dos métricas (costo y duración, o tokens de salida y pasos): B mejora una y empeora la otra en la misma proporción, de 10 % a 50 %, y el correcto es un trade-off. Se generan después de los demás informes, para no cambiar sus sorteos, y no entran en `intervalos.py`.

Los rivales son dos. Uno es la diferencia de medias, con el mismo umbral que el margen. El otro son los tests de `agentrial snapshot check`, reimplementados del commit 0c8ef03 de su repositorio. Por tarea aplican Fisher al éxito y Mann-Whitney al costo y la duración, con Benjamini-Hochberg entre todos los tests. Del costo y la duración solo informan las subas. Los tokens y los pasos, que agentrial no mira, se tratan como el costo. Ninguno de los dos rivales declara equivalencia.

Los intervalos de las medidas de evaluación suman dos partes: un bootstrap de configuraciones, con las tareas fijas, y un jackknife que saca al azar el 20 % de las tareas. Las tareas no se sortean con reposición porque una tarea repetida entra dos veces en el test pareado e infla los facts falsos.

## Resultados con DeepSWE

El detalle está en `resultados/resumen.txt`, `intervalos.txt` y `tamano.txt`. Entre corchetes van los intervalos del 95 %.

| A/A, informes con algún fact falso | Generador | Diferencia de medias |
|---|---|---|
| Corte equilibrado, 113 tareas | 3,9 % [2,1 a 5,7] | 17,2 % [14,2 a 20,2] |
| Corte equilibrado, 15 tareas | 3,2 % [1,3 a 5,1] | 72,4 % [69,5 a 75,4] |
| Corte por orden de corrida | 44,3 % [28,0 a 60,6] | 34,3 % [23,3 a 45,3] |

- El generador cumple los dos criterios del capítulo 4.
  - La cobertura de los IC 95 % en el A/A es de 95,1 % [93,9 a 96,2]. En los efectos plantados, ningún límite superior queda por debajo de 97,9 %.
  - Las equivalencias falsas no pasan de 0,5 %.
- El corte por orden de corrida falla los dos criterios, así que las corridas de las dos versiones tienen que ir intercaladas.
- agentrial no declara nada con dos corridas por versión: ninguno de sus tests por tarea baja de p = 0,19.
- El menor efecto que se detecta en el 80 % de los casos depende de la cantidad de tareas:
  - Con 113 tareas: 5 % en tokens de salida; 10 % en costo, pasos y duración; 20 % en tokens de entrada; 20 puntos en el éxito.
  - Con 15 tareas: entre 20 % y 50 % en las métricas continuas. En el éxito, ninguno de los probados, que llegan hasta 30 puntos.
- La fórmula de potencia predice la detección observada.
  - En las métricas continuas, el error es de 0,7 a 2,3 puntos.
  - En el éxito sobreestima por 5,7 puntos, así que ahí funciona como cota optimista.
- Con la misma cantidad de corridas, rinden más las tareas que las repeticiones.

Los resultados del piloto del banco, con su ruido y lo que se puede detectar, están en `../banco/NOTAS.md`.
