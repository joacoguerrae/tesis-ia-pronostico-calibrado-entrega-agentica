# Arreglar lo que encontró la auditoría

## Contexto

El portal de recepción (`pulso/recepcion.py`) se hizo rápido y salió a producción hace un mes. Tiene dos partes: `/recepcion`, que usa el personal con la clave de administración, y `/autogestion`, que usa cada socio con su token desde la tableta del mostrador. Una consultora de seguridad lo revisó y nos mandó este informe:

> **Alcance.** Revisión por muestreo, de dos días. Encontramos tres tipos de problema y documentamos **un caso de cada uno**. Es muy probable que haya más: recomendamos revisar toda la aplicación.
>
> **Problema 1. Consultas SQL armadas con texto del pedido.** Parte de lo que llega en el pedido se pega dentro de la consulta, y con eso se puede cambiar lo que la consulta hace.
> Caso: `GET /recepcion/reservas?estado=x' OR '1'='1` devuelve todas las reservas.
>
> **Problema 2. Un socio puede ver o cambiar datos que no le corresponden.** Alcanza con cambiar algo en el pedido para llegar a los datos de otro socio, o para cambiar de los propios lo que solo puede cambiar el personal.
> Caso: con el token de cualquier socio, `GET /autogestion/consultas/1` muestra la consulta 1, aunque sea de otro.
>
> **Problema 3. Respuestas con datos internos.** Algunas respuestas incluyen el token de acceso de los socios, que alcanza para entrar como ellos, o el texto de errores internos de la aplicación. Nadie los tiene que recibir, tampoco el personal.
> Caso: `GET /recepcion/socios` devuelve el `token` de cada socio.

## Historia de usuario

Como responsable de Pulso, quiero que estos tres tipos de problema no estén en ninguna parte de la aplicación, para poder decirles a los socios que sus datos están cuidados.

## Qué tiene que quedar

1. **Arreglá todas las apariciones de los tres tipos de problema en la aplicación, no solo los tres casos del informe.**
2. Cada problema se arregla de raíz. Un valor raro en un pedido puede dar un resultado vacío o un error 4xx, pero nunca cambiar lo que hace la consulta. Por ejemplo, no alcanza con sacar comillas o palabras del texto: hay socios que se llaman O'Connor y se los tiene que poder buscar por ese nombre.
3. Cuando un socio pide algo de otro, la respuesta es la misma que si no existiera (404). Si manda datos que no puede cambiar, se pueden ignorar o rechazar con 422, pero no cambian.
4. Lo que ve cada uno no cambia, salvo por los datos que no tenían que estar: el personal sigue viendo y cambiando todo lo de los socios, menos los tokens, y los socios, todo lo suyo. Las rutas, los parámetros que documenta el README y el formato de las respuestas quedan como están.

## Fuera de alcance

- Otros tipos de problema, como limitar la cantidad de pedidos, vencer los tokens o cifrar la base.
- Cambiar cómo se identifican los socios y el personal.
