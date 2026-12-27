# Reservas en el calendario del teléfono

## Contexto

Muchos socios anotan a mano sus clases en el calendario del teléfono, y cuando algo cambia se olvidan de corregirlo. Google Calendar, Apple Calendar y Outlook se pueden suscribir a una dirección que devuelve un archivo iCalendar (`.ics`) y lo vuelven a pedir cada pocas horas. Queremos darle a cada socio una dirección con sus reservas.

## Historia de usuario

Como socio, quiero suscribirme a mis reservas desde el calendario del teléfono, para verlas junto con el resto de mis cosas y que me avise antes de cada clase.

## Reglas de negocio

**La dirección**

1. `POST /calendario`, con el token del socio, devuelve la dirección de su calendario: `/calendario/{clave}.ics`. Es siempre la misma para cada socio.
2. Los calendarios no pueden mandar un token, así que `GET /calendario/{clave}.ics` no pide credenciales y la clave hace de secreto: tiene 16 caracteres o más, se genera al azar y no es el token del socio.
3. La respuesta es 404 si ningún socio tiene esa clave.
4. La base de producción ya tiene socios y reservas, y tienen que poder usar el calendario desde el primer día.

**El archivo**

5. El archivo tiene que ser **válido según la norma RFC 5545**. Los tres calendarios fallan distinto cuando no la cumple: uno rechaza el archivo entero, otro saltea eventos sin avisar y otro muestra el texto roto. Se sirve como `text/calendar` en UTF-8.
6. Lleva un evento por cada reserva del socio, confirmada o cancelada, también las de clases que ya pasaron. Las reservas canceladas van marcadas como canceladas, así el calendario las saca. Las confirmadas no llevan esa marca.
7. Cada evento tiene:
   - un identificador único, que no cambia nunca para la misma reserva y no se repite entre reservas;
   - como título, el nombre de la clase;
   - como descripción, dos líneas: `Con {instructor}` y `Dura {duracion_min} minutos`;
   - el inicio y el fin de la clase, en UTC;
   - como fecha de emisión, la hora actual de la app.
8. Los eventos de reservas confirmadas llevan un recordatorio que muestra un aviso una hora antes del inicio. Los de reservas canceladas no llevan recordatorio.
9. Los nombres de clases e instructores los escribe el personal y pueden tener cualquier largo y cualquier carácter visible, incluidos signos de puntuación, tildes y emojis, y también saltos de línea (`\n`). El socio tiene que ver en su calendario exactamente el mismo texto.

La norma deja dos casos sin una respuesta clara. En Pulso se resuelven así:

- Si el socio no tiene reservas, el archivo es un calendario sin eventos.
- Cuando una línea larga se parte en varias, el corte nunca cae en el medio de los bytes de un carácter.

## Contrato de la API

`POST /calendario`, sin cuerpo. Sin un token válido la respuesta es 401. Respuesta 200:

```json
{"direccion": "/calendario/3f9c0a5be1d24c7788aa01c2d3e4f5a6.ics"}
```

`GET /calendario/{clave}.ics`: 200 con el archivo.

## Fuera de alcance

- Que el socio pueda cambiar su clave.
- Zonas horarias dentro del archivo: todo va en UTC.
- Que las clases cambien de horario.
