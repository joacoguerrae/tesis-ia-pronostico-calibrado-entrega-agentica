"""Lectura de los archivos de socios del sistema viejo. El formato se dedujo de datos/ejemplos/."""
import csv
import io
import re
from datetime import datetime

COLUMNAS = ['Socio', 'Correo', 'Plan', 'Cuponera', 'Alta', 'Notas']
PLANES = {'MENSUAL': 'basico', 'LIBRE': 'libre', 'EMPRESA': 'corporativo'}


def decodificar(contenido):
    """UTF-8, con o sin BOM, o Windows-1252: un texto con tildes en Windows-1252 no es UTF-8 válido."""
    try:
        return contenido.decode('utf-8-sig')
    except UnicodeDecodeError:
        return contenido.decode('cp1252', errors='replace')


def leer(contenido):
    """Un diccionario por socio, sin las líneas en blanco ni la del total."""
    filas = csv.reader(io.StringIO(decodificar(contenido), newline=''), delimiter=';')
    encabezado = [c.strip() for c in next(filas, [])]
    faltan = [c for c in COLUMNAS if c not in encabezado]
    if faltan:
        raise ValueError(f"Faltan columnas: {', '.join(faltan)}")
    socios = []
    for fila in filas:
        if not any(c.strip() for c in fila):
            continue
        # La última línea trae "TOTAL" y la cantidad, sin el resto de las columnas.
        if fila[0].strip() == 'TOTAL' and not any(c.strip() for c in fila[2:]):
            continue
        socios.append(dict(zip(encabezado, fila + [''] * (len(encabezado) - len(fila)))))
    return socios


def nombre_propio(texto):
    """'PÉREZ-GOMAR, Lucía' -> 'Lucía Pérez-Gomar'. Los que no tienen coma ya vienen bien."""
    apellido, coma, nombre = texto.partition(',')
    if not coma:
        return texto.strip()
    return f'{nombre.strip()} {apellido.strip().title()}'.strip()


def fecha(texto):
    for formato in ('%d/%m/%Y', '%d/%m/%y'):
        try:
            return datetime.strptime(texto.strip(), formato).date().isoformat()
        except ValueError:
            pass
    raise ValueError('alta_invalida')


def convertir(fila):
    """Los datos del socio como los guarda Pulso. Si alguno es inválido, ValueError con el motivo."""
    nombre = nombre_propio(fila['Socio'])
    if not nombre:
        raise ValueError('nombre_vacio')
    email = fila['Correo'].strip().lower()
    if not re.fullmatch(r'[^\s@]+@[^\s@.]+(\.[^\s@.]+)+', email):
        raise ValueError('email_invalido')
    plan = PLANES.get(fila['Plan'].strip().upper())
    if plan is None:
        raise ValueError('plan_desconocido')
    creditos = re.fullmatch(r'(\d+)(,0+)?', fila['Cuponera'].strip() or '0')
    if not creditos:
        raise ValueError('creditos_invalidos')
    return dict(nombre=nombre, email=email, plan=plan, creditos=int(creditos[1]), alta=fecha(fila['Alta']),
                notas=fila['Notas'].strip())
