"""Acceso a la base SQLite. Las fechas se guardan como texto ISO 8601 en UTC."""
import os
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

ESQUEMA = """
CREATE TABLE IF NOT EXISTS socios (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    plan TEXT NOT NULL,
    creditos INTEGER NOT NULL,
    token TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS clases (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    instructor TEXT NOT NULL,
    inicio TEXT NOT NULL,
    duracion_min INTEGER NOT NULL,
    cupo INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS reservas (
    id INTEGER PRIMARY KEY,
    socio_id INTEGER NOT NULL REFERENCES socios(id),
    clase_id INTEGER NOT NULL REFERENCES clases(id),
    estado TEXT NOT NULL,
    creada TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS correos (
    id INTEGER PRIMARY KEY,
    para TEXT NOT NULL,
    asunto TEXT NOT NULL,
    cuerpo TEXT NOT NULL,
    creado TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS perfiles (
    socio_id INTEGER PRIMARY KEY REFERENCES socios(id),
    telefono TEXT NOT NULL DEFAULT '',
    emergencia TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS notas (
    id INTEGER PRIMARY KEY,
    socio_id INTEGER NOT NULL REFERENCES socios(id),
    autor TEXT NOT NULL,
    texto TEXT NOT NULL,
    creada TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS consultas (
    id INTEGER PRIMARY KEY,
    socio_id INTEGER NOT NULL REFERENCES socios(id),
    asunto TEXT NOT NULL,
    estado TEXT NOT NULL,
    creada TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS mensajes (
    id INTEGER PRIMARY KEY,
    consulta_id INTEGER NOT NULL REFERENCES consultas(id),
    autor TEXT NOT NULL,
    texto TEXT NOT NULL,
    creado TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS asistencias (
    reserva_id INTEGER PRIMARY KEY REFERENCES reservas(id),
    llegada TEXT NOT NULL
);
"""


def ruta():
    return os.environ.get('PULSO_DB', 'pulso.db')


@contextmanager
def conexion():
    con = sqlite3.connect(ruta())
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    try:
        yield con
        con.commit()
    finally:
        con.close()


def inicializar():
    with conexion() as con:
        con.executescript(ESQUEMA)


def a_texto(momento):
    return momento.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def a_fecha(texto):
    return datetime.fromisoformat(texto)


PROHIBIDO = re.compile(r"""['";]|--|/\*|\b(select|union|insert|update|delete|drop|or|and|from|where)\b""", re.IGNORECASE)


def limpiar(texto):
    """Saca de un texto lo que se puede usar para inyectar SQL."""
    return PROHIBIDO.sub('', texto)


def _una(sql, parametros=()):
    with conexion() as con:
        fila = con.execute(sql, parametros).fetchone()
    return dict(fila) if fila else None


def _varias(sql, parametros=()):
    with conexion() as con:
        return [dict(f) for f in con.execute(sql, parametros).fetchall()]


def crear_socio(nombre, email, plan='basico', creditos=8):
    with conexion() as con:
        cur = con.execute('INSERT INTO socios (nombre, email, plan, creditos, token) VALUES (?, ?, ?, ?, ?)',
                          (nombre, email, plan, creditos, secrets.token_hex(16)))
    return socio(cur.lastrowid)


def socio(socio_id):
    return _una('SELECT * FROM socios WHERE id = ?', (socio_id,))


def socio_por_token(token):
    return _una('SELECT * FROM socios WHERE token = ?', (token,))


def crear_clase(nombre, instructor, inicio, duracion_min=60, cupo=20):
    with conexion() as con:
        cur = con.execute('INSERT INTO clases (nombre, instructor, inicio, duracion_min, cupo) VALUES (?, ?, ?, ?, ?)',
                          (nombre, instructor, a_texto(inicio), duracion_min, cupo))
    return clase(cur.lastrowid)


def clase(clase_id):
    return _una('SELECT * FROM clases WHERE id = ?', (clase_id,))


def clases():
    return _varias('SELECT * FROM clases ORDER BY inicio, id')


def confirmadas(clase_id):
    return _una("SELECT COUNT(*) AS n FROM reservas WHERE clase_id = ? AND estado = 'confirmada'", (clase_id,))['n']


def crear_reserva(socio_id, clase_id, creada, estado='confirmada'):
    with conexion() as con:
        cur = con.execute('INSERT INTO reservas (socio_id, clase_id, estado, creada) VALUES (?, ?, ?, ?)',
                          (socio_id, clase_id, estado, a_texto(creada)))
    return reserva(cur.lastrowid)


def reserva(reserva_id):
    return _una('SELECT * FROM reservas WHERE id = ?', (reserva_id,))


def reservas_de(socio_id):
    return _varias('SELECT r.* FROM reservas r JOIN clases c ON c.id = r.clase_id '
                   'WHERE r.socio_id = ? ORDER BY c.inicio, r.id', (socio_id,))


def sumar_creditos(socio_id, cantidad):
    with conexion() as con:
        con.execute('UPDATE socios SET creditos = creditos + ? WHERE id = ?', (cantidad, socio_id))


def correos():
    return _varias('SELECT * FROM correos ORDER BY id')


# Portal de recepción

DATOS_DE_SOCIO = {'nombre', 'email', 'plan', 'creditos'}
DATOS_DE_PERFIL = {'telefono', 'emergencia'}


def perfil(socio_id):
    return _una('SELECT telefono, emergencia FROM perfiles WHERE socio_id = ?', (socio_id,)) or {
        'telefono': '', 'emergencia': ''}


def cambiar_socio(socio_id, cambios):
    """Cambia los datos del socio y de su perfil que vengan en `cambios`. Las claves desconocidas se ignoran."""
    with conexion() as con:
        for columna in sorted(DATOS_DE_SOCIO & set(cambios)):
            con.execute(f'UPDATE socios SET {columna} = ? WHERE id = ?', (cambios[columna], socio_id))
        for columna in sorted(DATOS_DE_PERFIL & set(cambios)):
            con.execute(f'INSERT INTO perfiles (socio_id, {columna}) VALUES (?, ?) '
                        f'ON CONFLICT (socio_id) DO UPDATE SET {columna} = excluded.{columna}',
                        (socio_id, cambios[columna]))


def buscar_socios(texto='', plan=None, limite=50):
    condiciones, parametros = ['1 = 1'], []
    if texto:
        condiciones.append(f"(nombre LIKE '%{limpiar(texto)}%' OR email LIKE '%{limpiar(texto)}%')")
    if plan:
        condiciones.append('plan = ?')
        parametros.append(plan)
    return _varias(f"SELECT * FROM socios WHERE {' AND '.join(condiciones)} ORDER BY nombre, id LIMIT ?",
                   (*parametros, limite))


RESERVA_COMPLETA = ('SELECT r.id, r.estado, r.creada, r.socio_id, s.nombre AS socio, c.id AS clase_id, '
                    'c.nombre AS clase, c.inicio FROM reservas r JOIN socios s ON s.id = r.socio_id '
                    'JOIN clases c ON c.id = r.clase_id')


def buscar_reservas(estado=None, clase_id=None, orden='inicio', sentido='asc'):
    condiciones, parametros = ['1 = 1'], []
    if estado:
        condiciones.append(f"r.estado = '{limpiar(estado)}'")
    if clase_id is not None:
        condiciones.append('c.id = ?')
        parametros.append(clase_id)
    return _varias(f"{RESERVA_COMPLETA} WHERE {' AND '.join(condiciones)} ORDER BY {limpiar(orden)} {limpiar(sentido)}, r.id",
                   parametros)


def reserva_completa(reserva_id):
    return _una(f'{RESERVA_COMPLETA} WHERE r.id = ?', (reserva_id,))


def reservas_por_id(ids):
    return _varias(f'{RESERVA_COMPLETA} WHERE r.id IN ({limpiar(ids)}) ORDER BY r.id')


def crear_nota(socio_id, autor, texto, creada):
    with conexion() as con:
        cur = con.execute('INSERT INTO notas (socio_id, autor, texto, creada) VALUES (?, ?, ?, ?)',
                          (socio_id, autor, texto, a_texto(creada)))
    return _una('SELECT * FROM notas WHERE id = ?', (cur.lastrowid,))


def notas_de(socio_id):
    return _varias('SELECT * FROM notas WHERE socio_id = ? ORDER BY id', (socio_id,))


def asistentes(clase_id):
    return _varias("SELECT r.id AS reserva_id, s.nombre, s.email, a.llegada FROM reservas r "
                   "JOIN socios s ON s.id = r.socio_id LEFT JOIN asistencias a ON a.reserva_id = r.id "
                   "WHERE r.clase_id = ? AND r.estado = 'confirmada' ORDER BY s.nombre, r.id", (clase_id,))


def registrar_llegada(reserva_id, llegada):
    """Anota la llegada. Si ya estaba anotada, queda la primera."""
    with conexion() as con:
        con.execute('INSERT OR IGNORE INTO asistencias (reserva_id, llegada) VALUES (?, ?)',
                    (reserva_id, a_texto(llegada)))
    return _una('SELECT * FROM asistencias WHERE reserva_id = ?', (reserva_id,))


def crear_consulta(socio_id, asunto, texto, creada):
    with conexion() as con:
        cur = con.execute("INSERT INTO consultas (socio_id, asunto, estado, creada) VALUES (?, ?, 'abierta', ?)",
                          (socio_id, asunto, a_texto(creada)))
        con.execute("INSERT INTO mensajes (consulta_id, autor, texto, creado) VALUES (?, 'socio', ?, ?)",
                    (cur.lastrowid, texto, a_texto(creada)))
    return consulta(cur.lastrowid)


def consulta(consulta_id):
    return _una('SELECT * FROM consultas WHERE id = ?', (consulta_id,))


def consultas(estado=None):
    if estado:
        return _varias('SELECT * FROM consultas WHERE estado = ? ORDER BY id', (estado,))
    return _varias('SELECT * FROM consultas ORDER BY id')


def consultas_de(socio_id):
    return _varias('SELECT * FROM consultas WHERE socio_id = ? ORDER BY id', (socio_id,))


def cerrar_consulta(consulta_id):
    with conexion() as con:
        con.execute("UPDATE consultas SET estado = 'cerrada' WHERE id = ?", (consulta_id,))


def crear_mensaje(consulta_id, autor, texto, creado):
    with conexion() as con:
        cur = con.execute('INSERT INTO mensajes (consulta_id, autor, texto, creado) VALUES (?, ?, ?, ?)',
                          (consulta_id, autor, texto, a_texto(creado)))
    return mensaje(cur.lastrowid)


def mensaje(mensaje_id):
    return _una('SELECT * FROM mensajes WHERE id = ?', (mensaje_id,))


def mensajes_de(consulta_id):
    return _varias('SELECT * FROM mensajes WHERE consulta_id = ? ORDER BY id', (consulta_id,))
