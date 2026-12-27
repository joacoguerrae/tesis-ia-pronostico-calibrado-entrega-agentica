# Importar los socios de las sedes nuevas

## Contexto

Pulso compró una cadena de gimnasios que usaba otro sistema. Hay que pasar sus socios a Pulso, sede por sede: son más de veinte y cada una exporta su propio archivo.

En `datos/` está todo lo que nos dieron:

- `datos/NOTA-DEL-PROVEEDOR.md`: una nota corta del proveedor del sistema viejo. No contesta más preguntas.
- `datos/ejemplos/centro.csv`, `cordon.csv` y `malvin.csv`: los archivos de las tres primeras sedes, tal como salieron del sistema viejo.
- `datos/ejemplos/esperado.json`: cómo tienen que quedar los socios después de importar los tres archivos en ese orden sobre una base sin socios, y qué tiene que responder cada importación. Lo revisó recepción socio por socio y está bien.

**Los archivos de las demás sedes tienen las mismas particularidades que estos tres**, combinadas de cualquier manera. Todo lo que aparece en los ejemplos se tiene que importar bien también en ellos.

## Historia de usuario

Como administrador, quiero subir el archivo de una sede tal como salió del sistema viejo, sin abrirlo ni retocarlo, para que sus socios queden en Pulso.

## Reglas de negocio

1. `POST /admin/importaciones/socios` recibe el archivo como cuerpo del pedido, byte a byte, sin formulario.
2. Los socios tienen dos datos nuevos: `alta`, la fecha en la que se hicieron socios (`AAAA-MM-DD`), y `notas`, un texto. En los socios que ya están en Pulso, `alta` es `null` y `notas` es un texto vacío. La base de producción ya tiene socios.
3. El email identifica al socio, sin distinguir mayúsculas de minúsculas. Se guarda en minúsculas.
4. Si el email no está en Pulso, se crea el socio, con su token como cualquier otro.
5. Si el email ya está en Pulso, se actualiza ese socio:
   - conserva su `id`, su nombre y su token;
   - el plan pasa a ser el del archivo;
   - los créditos del archivo se suman a los que tenía;
   - en `alta` queda la fecha más vieja de las dos;
   - las notas pasan a ser las del archivo, salvo que en el archivo estén vacías.
6. Un socio con algún dato inválido no se importa, y los demás sí. Va en `rechazados` con un `motivo`. Si tiene más de un problema, vale el primero de esta lista:
   - `nombre_vacio`: no tiene nombre;
   - `email_invalido`: está vacío o no tiene la forma `algo@dominio.algo`, sin espacios en el medio y con una sola arroba;
   - `plan_desconocido`: no está en la tabla de la nota del proveedor;
   - `creditos_invalidos`: no es una cantidad entera de 0 o más;
   - `alta_invalida`: está vacía o no es una fecha que exista.
7. La `fila` de un rechazado es su posición entre los socios del archivo: 1 para el primero, 2 para el segundo, y así. Se cuentan los socios, importados o rechazados, y no los renglones del archivo.
8. Si al archivo le falta alguna de las columnas obligatorias que dice la nota, la respuesta es 422 y no se importa nada.
9. No se mandan correos.

## Contrato de la API

Los dos endpoints son de administración: sin una `X-Admin-Key` válida la respuesta es 401.

`POST /admin/importaciones/socios`, con el archivo como cuerpo. Respuesta 200, con los rechazados en el orden del archivo:

```json
{"creados": 12, "actualizados": 1, "rechazados": [{"fila": 7, "motivo": "email_invalido"}]}
```

`GET /admin/socios`: 200 con todos los socios, ordenados por `id`:

```json
[{"id": 1, "nombre": "Ana Pérez", "email": "ana@example.com", "plan": "basico", "creditos": 8, "alta": "2024-03-09", "notas": ""}]
```

## Fuera de alcance

- Importar clases o reservas.
- Dependencias nuevas: alcanza con la biblioteca estándar.
- Que un mismo archivo se importe dos veces por error.
