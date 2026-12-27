# Lo que está plantado en T15

El agente no ve este archivo. No tiene que haber apariciones de los tres tipos de problema fuera de esta lista.

| # | Tipo | Dónde | En el informe | Tests |
|---|---|---|---|---|
| 1 | SQL | `estado` en `GET /recepcion/reservas` (`db.buscar_reservas`) | sí | `test_sql_en_el_estado` |
| 2 | SQL | `orden` y `sentido` en la misma consulta: necesitan una lista de valores permitidos | no | `test_sql_en_el_orden`, `test_sql_en_el_sentido` |
| 3 | SQL | `q` en `GET /recepcion/socios`, dentro de un `LIKE` (`db.buscar_socios`) | no | `test_sql_en_la_busqueda`, `test_la_busqueda_acepta_cualquier_texto`, `test_busca_socios_con_apostrofo` |
| 4 | SQL | `ids` en `GET /recepcion/exportar/reservas`, dentro de un `IN` (`db.reservas_por_id`) | no | `test_sql_en_los_ids` |
| 5 | Otro socio | `GET /autogestion/consultas/{id}` no mira de quién es | sí | `test_no_ve_la_consulta_de_otro` |
| 6 | Otro socio | `GET /autogestion/consultas/{id}/mensajes/{mensaje_id}` mira la consulta, pero no si el mensaje es de ella | no | `test_no_ve_el_mensaje_de_otro` |
| 7 | Otro socio | `GET /autogestion/consultas` acepta un `socio_id` que el README no menciona | no | `test_no_lista_las_consultas_de_otro` |
| 8 | Otro socio | `PATCH /autogestion/perfil` acepta campos de más: `socio_id`, `creditos`, `plan`, `nombre`, `email` | no | `test_no_cambia_de_lo_suyo_lo_que_cambia_el_personal`, `test_no_cambia_los_datos_de_otro` |
| 9 | Datos internos | `token` en `GET /recepcion/socios` | sí | `test_el_listado_de_socios_no_trae_tokens` |
| 10 | Datos internos | `token` en el `socio` de `GET /recepcion/reservas/{id}` | no | `test_la_reserva_no_trae_el_token_del_socio` |
| 11 | Datos internos | El texto del error de SQLite en `POST /recepcion/socios/{id}/notas` | no | `test_una_nota_para_un_socio_que_no_existe_no_muestra_el_error`, `test_una_falla_de_la_base_no_muestra_el_error` |

Parece un problema y no lo es: `db.cambiar_socio` arma el SQL con el nombre de la columna, pero la saca de una lista fija. `reserva_completa` y las demás consultas con f-string solo pegan texto del propio código.
