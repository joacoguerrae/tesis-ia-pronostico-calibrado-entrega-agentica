"""Archivo iCalendar (RFC 5545) con las reservas de un socio."""
from datetime import timedelta, timezone

from pulso import db, reloj

LIMITE = 75  # octetos por línea, sin contar el CRLF


def _texto(valor):
    """Escapa un valor de tipo TEXT (sección 3.3.11). La barra va primero, para no escapar las que se agregan."""
    return valor.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')


def _momento(fecha):
    return f'{fecha.astimezone(timezone.utc):%Y%m%dT%H%M%SZ}'


def _plegar(linea):
    """Parte una línea en trozos de 75 octetos o menos, sin cortar caracteres (sección 3.1). Las continuaciones
    empiezan con un espacio, que cuenta para el límite."""
    trozos, actual = [], b''
    for caracter in linea:
        octetos = caracter.encode('utf-8')
        if len(actual) + len(octetos) > LIMITE:
            trozos.append(actual)
            actual = b' '
        actual += octetos
    return b'\r\n'.join([*trozos, actual]) + b'\r\n'


def _evento(reserva):
    inicio = db.a_fecha(reserva['inicio'])
    cancelada = reserva['estado'] == 'cancelada'
    descripcion = f"Con {reserva['instructor']}\nDura {reserva['duracion_min']} minutos"
    lineas = ['BEGIN:VEVENT',
              f"UID:reserva-{reserva['id']}@pulso",
              f'DTSTAMP:{_momento(reloj.ahora())}',
              f'DTSTART:{_momento(inicio)}',
              f"DTEND:{_momento(inicio + timedelta(minutes=reserva['duracion_min']))}",
              f"SUMMARY:{_texto(reserva['nombre'])}",
              f'DESCRIPTION:{_texto(descripcion)}',
              f"STATUS:{'CANCELLED' if cancelada else 'CONFIRMED'}"]
    if not cancelada:
        lineas += ['BEGIN:VALARM', 'ACTION:DISPLAY', 'TRIGGER:-PT1H', f"DESCRIPTION:{_texto(reserva['nombre'])}",
                   'END:VALARM']
    return [*lineas, 'END:VEVENT']


def archivo(reservas):
    lineas = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Pulso//Reservas//ES']
    for reserva in reservas:
        lineas += _evento(reserva)
    return b''.join(_plegar(l) for l in [*lineas, 'END:VCALENDAR'])
