# Suplencias de instructores

## Contexto

Cuando un instructor avisa que va a faltar unos días, recepción reasigna sus clases a mano: mira quién sabe dar cada una, quién está libre a esa hora y quién no está pasado de clases. Lleva horas, y muchas veces quedan clases sin cubrir que se podían cubrir repartiendo mejor. Queremos que lo haga la app.

## Historia de usuario

Como recepcionista, quiero pedir las suplencias de un instructor para un período y que la app reparta sus clases entre los demás, para suspender la menor cantidad posible.

## Reglas de negocio

**Instructores**

1. `PUT /admin/instructores/{nombre}` registra a un instructor, o reemplaza sus datos si ya estaba. `disciplinas` son los nombres de las clases que puede dar, escritos igual que el `nombre` de la clase, y `max_clases_semana` es la cantidad máxima de clases que puede dar por semana. El `nombre` es el que aparece en el `instructor` de las clases.
2. La respuesta es 422 si falta un dato, si `disciplinas` está vacía o tiene un nombre vacío, o si `max_clases_semana` es menor que 1.

**Suplencias**

3. `POST /admin/suplencias` busca suplentes para las clases de `instructor` que empiezan entre `desde` y `hasta`, las dos fechas incluidas y en hora de Montevideo. Las clases que ya empezaron no se tocan.
4. Un instructor puede tomar una de esas clases si cumple todo esto:
   - está registrado y no es el que falta;
   - la clase es de una de sus `disciplinas`;
   - no tiene otra clase que se superponga con ella. Si una termina justo cuando empieza la otra, no se superponen;
   - no pasa su `max_clases_semana`. Se cuentan todas las clases que tiene esa semana, hayan empezado o no: las que ya eran suyas y las que toma como suplente. La semana va de lunes a domingo en hora de Montevideo, y cada clase cuenta en la semana en la que empieza.
5. **Se cubre la mayor cantidad posible de clases.** Si se puede llegar a esa cantidad de varias maneras, cualquiera sirve.
6. Las clases cubiertas pasan a tener el `instructor` nuevo y no cambia nada más: conservan su `id`, su horario y sus reservas. Las que no se pudieron cubrir quedan como estaban.
7. Por cada clase cubierta, cada socio con una reserva confirmada recibe un correo con el asunto `Cambio de instructor: {nombre de la clase} el {fecha y hora}`, por ejemplo `Cambio de instructor: Yoga el 17/11 a las 19:00`. El cuerpo es libre.
8. La respuesta es 404 si el instructor que falta no está registrado, y 422 si falta un dato, si una fecha es inválida o si `hasta` es anterior a `desde`. Un pedido rechazado no cambia nada.

Hoy ningún instructor tiene dos clases que se superpongan entre sí, y se puede contar con eso.

## Contrato de la API

Todos los endpoints de este pedido son de administración: sin una `X-Admin-Key` válida la respuesta es 401.

`PUT /admin/instructores/Sofía`:

```json
{"disciplinas": ["Yoga", "Pilates"], "max_clases_semana": 12}
```

Respuesta 200:

```json
{"nombre": "Sofía", "disciplinas": ["Yoga", "Pilates"], "max_clases_semana": 12}
```

`GET /admin/instructores/{nombre}`: 200 con el mismo formato, o 404 si no está registrado.

`POST /admin/suplencias`:

```json
{"instructor": "Sofía", "desde": "2026-11-16", "hasta": "2026-11-29"}
```

Respuesta 200, con las dos listas ordenadas por el inicio de la clase. `sin_cubrir` tiene los `id` de las clases que no se pudieron cubrir:

```json
{"cubiertas": [{"clase_id": 41, "instructor": "Leo"}, {"clase_id": 44, "instructor": "Marta"}], "sin_cubrir": [47]}
```

## Fuera de alcance

- Avisar a los instructores.
- Suspender las clases que quedan sin cubrir.
- Deshacer una suplencia.
