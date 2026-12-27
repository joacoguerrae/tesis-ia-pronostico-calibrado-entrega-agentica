"""Lector estricto de iCalendar (RFC 5545) para los tests. Falla con AssertionError ante lo que la norma no permite.

Solo exige lo obligatorio de la norma para lo que pide la tarea. Lo opcional (otras propiedades, X-..., nombres en
minúscula, continuaciones con tabulador) se acepta.
"""
import re
from datetime import datetime, timedelta, timezone

NOMBRE = re.compile(r'[A-Za-z0-9-]+')
PARAMETRO = re.compile(r';([A-Za-z0-9-]+)=((?:"[^"\x00-\x08\x0a-\x1f\x7f]*"|[^";:,\x00-\x08\x0a-\x1f\x7f]*)'
                       r'(?:,(?:"[^"\x00-\x08\x0a-\x1f\x7f]*"|[^";:,\x00-\x08\x0a-\x1f\x7f]*))*)')
DURACION = re.compile(r'([+-]?)P(?:(\d+)W|(?:(\d+)D)?(?:T(?=\d)(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?)')


class Componente:
    def __init__(self, nombre):
        self.nombre, self.propiedades, self.hijos = nombre, [], []

    def todas(self, nombre):
        return [(p, v) for n, p, v in self.propiedades if n == nombre]

    def una(self, nombre):
        """El valor de una propiedad que tiene que estar exactamente una vez."""
        valores = self.todas(nombre)
        assert len(valores) == 1, f'{self.nombre} tiene {len(valores)} veces {nombre}'
        return valores[0]

    def a_lo_sumo_una(self, *nombres):
        for n in nombres:
            assert len(self.todas(n)) <= 1, f'{self.nombre} repite {n}'

    def de_tipo(self, nombre):
        return [h for h in self.hijos if h.nombre == nombre]


def lineas(datos):
    """Las líneas de contenido, ya desplegadas, de los bytes del archivo."""
    assert datos.endswith(b'\r\n'), 'la última línea no termina en CRLF'
    fisicas = datos[:-2].split(b'\r\n')
    for l in fisicas:
        assert b'\n' not in l and b'\r' not in l, f'hay un fin de línea que no es CRLF: {l[:80]!r}'
        assert l, 'hay una línea vacía'
        assert len(l) <= 75, f'una línea tiene {len(l)} octetos: {l!r}'
        try:
            l.decode('utf-8')
        except UnicodeDecodeError:
            raise AssertionError(f'una línea corta un carácter por la mitad o no es UTF-8: {l!r}') from None
    assert fisicas[0][:1] not in b' \t', 'el archivo empieza con una continuación'
    logicas = []
    for l in fisicas:
        texto = l.decode('utf-8')
        if texto[0] in ' \t':
            logicas[-1] += texto[1:]
        else:
            logicas.append(texto)
    return logicas


def propiedad(linea):
    nombre = NOMBRE.match(linea)
    assert nombre, f'línea sin nombre de propiedad: {linea!r}'
    i, parametros = nombre.end(), {}
    while m := PARAMETRO.match(linea, i):
        parametros[m[1].upper()], i = m[2].strip('"'), m.end()
    assert linea[i:i + 1] == ':', f'línea mal formada: {linea!r}'
    valor = linea[i + 1:]
    assert not re.search(r'[\x00-\x08\x0a-\x1f\x7f]', valor), f'caracteres de control en {linea!r}'
    return nombre[0].upper(), parametros, valor


def leer(datos):
    """El VCALENDAR del archivo, con sus componentes."""
    raiz = Componente('raíz')
    pila = [raiz]
    for linea in lineas(datos):
        nombre, parametros, valor = propiedad(linea)
        if nombre == 'BEGIN':
            nuevo = Componente(valor.upper())
            pila[-1].hijos.append(nuevo)
            pila.append(nuevo)
        elif nombre == 'END':
            assert len(pila) > 1 and pila[-1].nombre == valor.upper(), f'END:{valor} fuera de lugar'
            pila.pop()
        else:
            assert len(pila) > 1, f'{nombre} está fuera del calendario'
            assert not pila[-1].hijos or pila[-1].nombre != 'VCALENDAR', \
                f'{nombre} va antes de los componentes del calendario'
            pila[-1].propiedades.append((nombre, parametros, valor))
    assert len(pila) == 1, f'falta END:{pila[-1].nombre}'
    assert [h.nombre for h in raiz.hijos] == ['VCALENDAR'], 'el archivo no es un solo VCALENDAR'
    return raiz.hijos[0]


def texto(valor):
    """Desescapa un valor de tipo TEXT. Comas, punto y coma y barras invertidas tienen que venir escapadas."""
    salida, i = '', 0
    while i < len(valor):
        c = valor[i]
        if c == '\\':
            siguiente = valor[i + 1:i + 2]
            assert siguiente and siguiente in '\\;,nN', f'secuencia de escape inválida en {valor!r}'
            salida += '\n' if siguiente in 'nN' else siguiente
            i += 2
            continue
        assert c not in ',;', f'{c!r} sin escapar en {valor!r}'
        salida, i = salida + c, i + 1
    return salida


def momento(parametros, valor):
    """Un DATE-TIME en UTC."""
    assert parametros.get('VALUE', 'DATE-TIME').upper() == 'DATE-TIME', f'no es una fecha con hora: {valor}'
    assert 'TZID' not in parametros, 'una fecha en UTC no lleva TZID'
    assert re.fullmatch(r'\d{8}T\d{6}Z', valor), f'fecha en UTC mal escrita: {valor!r}'
    return datetime.strptime(valor, '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)


def duracion(valor):
    m = DURACION.fullmatch(valor)
    assert m and any(m.groups()[1:]), f'duración mal escrita: {valor!r}'
    s, d, h, mi, se = (int(x or 0) for x in m.groups()[1:])
    total = timedelta(weeks=s, days=d, hours=h, minutes=mi, seconds=se)
    return -total if m[1] == '-' else total


def fin(evento):
    """El fin del evento, venga como DTEND o como DURATION."""
    finales, duraciones = evento.todas('DTEND'), evento.todas('DURATION')
    assert len(finales) + len(duraciones) == 1, 'el evento lleva un DTEND o un DURATION, y uno solo'
    if finales:
        return momento(*finales[0])
    return momento(*evento.una('DTSTART')) + duracion(duraciones[0][1])


def aviso(evento, alarma):
    """Cuándo suena un recordatorio."""
    parametros, valor = alarma.una('TRIGGER')
    if parametros.get('VALUE', '').upper() == 'DATE-TIME':
        return momento(parametros, valor)
    desde_el_fin = parametros.get('RELATED', 'START').upper() == 'END'
    return (fin(evento) if desde_el_fin else momento(*evento.una('DTSTART'))) + duracion(valor)
