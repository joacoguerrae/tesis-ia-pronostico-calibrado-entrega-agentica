# Particularidades del formato de T14

El agente no ve este archivo. Cada particularidad que usa un test tiene que aparecer en los ejemplos: si no aparece, el test está mal. `aceptacion/ejemplos/` es una copia de `inicial/datos/ejemplos/` y las dos tienen que ser iguales.

| Particularidad | Dónde aparece | Tests, además de los ejemplos y los archivos al azar |
|---|---|---|
| UTF-8 con BOM | centro | `test_codificaciones[utf-8-sig]` |
| Windows-1252, con raya y comillas tipográficas | cordon (Silvia, Nora) | `test_codificaciones[cp1252]` |
| UTF-8 sin BOM | malvin | `test_codificaciones[utf-8]` |
| Punto y coma dentro de un campo entre comillas | centro (María José), cordon (Nora), malvin (Hugo) | `test_campos_entre_comillas` |
| Comillas dobladas | centro (Patricio), malvin (Hugo) | `test_campos_entre_comillas` |
| Salto de línea dentro de un campo | centro (Julia), cordon (Elena) | `test_campos_entre_comillas`, numeración de `test_rechaza_los_invalidos_y_sigue_con_los_demas` |
| Comillas sueltas en un campo sin comillas | centro (Iñaki) | `test_comillas_sueltas_en_un_campo_sin_comillas` |
| Todos los campos de una fila entre comillas | cordon (Nora) | archivos al azar |
| Fecha `dd/mm/aaaa` | centro, malvin | `test_fechas` |
| Fecha `d/m/aa`, de este siglo y del anterior | cordon (Diego 24, Silvia 98, Elena 00), malvin (Diego 97, Sofía 08) | `test_fechas` |
| Créditos `8`, `8,0` y vacío (0) | centro (Iñaki, vacío), cordon (`8,0`) | `test_creditos` |
| `APELLIDO, Nombre`, con apellidos compuestos, con apóstrofo y con guion | centro | `test_nombres` |
| `Nombre Apellido` | malvin | `test_nombres` |
| Email con mayúsculas o espacios al borde | centro (María José, Iñaki), cordon (Ana), malvin (Hugo) | `test_emails` |
| Plan en mayúsculas, minúsculas o capitalizado | cordon, malvin | `test_planes` |
| Columnas en otro orden | cordon, malvin | `test_columnas_en_otro_orden_y_con_telefono` |
| Columna `Tel` de más | cordon | `test_columnas_en_otro_orden_y_con_telefono` |
| Líneas vacías y líneas solo con separadores | centro, cordon, malvin | `test_las_lineas_en_blanco_y_el_total_no_son_socios` |
| Línea final `TOTAL;n`, con y sin líneas después | los tres | `test_las_lineas_en_blanco_y_el_total_no_son_socios` |
| El mismo socio en dos archivos | Ana (centro y cordon), Diego (cordon y malvin) | `test_actualiza_al_socio_que_ya_esta`, `test_queda_el_alta_mas_vieja_y_no_se_pisan_las_notas_con_vacio` |
