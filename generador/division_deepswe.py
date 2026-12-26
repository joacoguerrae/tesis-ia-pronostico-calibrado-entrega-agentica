"""Divide las configuraciones de DeepSWE en una mitad de desarrollo y otra de prueba (sección 4.3).

El sorteo se hace una sola vez: el resultado queda en division_deepswe.json y el script no lo pisa.
Todo ajuste del generador se hace solo con la mitad de desarrollo.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

import deepswe

SALIDA = Path(__file__).parent / 'division_deepswe.json'
SEMILLA = 2026
PREFIJOS = {'claude-': 'Anthropic', 'gpt-': 'OpenAI', 'gemini-': 'Google'}
PROVEEDORES = [*PREFIJOS.values(), 'resto']
REGLA = ('Dentro de cada proveedor, los modelos se mezclan al azar y cada uno va, con todas sus configuraciones, '
         'a la mitad que hasta ahí tiene menos configuraciones de ese proveedor (en un empate, a desarrollo).')


def proveedor(modelo):
    return next((p for prefijo, p in PREFIJOS.items() if modelo.startswith(prefijo)), 'resto')


def dividir(configuraciones, semilla=SEMILLA):
    """Las listas de desarrollo y prueba. Recibe solo las columnas `version` y `modelo`: el sorteo no ve
    ninguna métrica."""
    if set(configuraciones.columns) != {'version', 'modelo'}:
        raise ValueError('La división recibe solo las columnas version y modelo')
    rng = np.random.default_rng(semilla)
    por_modelo = configuraciones.drop_duplicates().groupby('modelo').version.apply(sorted)
    desarrollo, prueba = [], []
    for p in PROVEEDORES:
        modelos = sorted(m for m in por_modelo.index if proveedor(m) == p)
        en_desarrollo = en_prueba = 0
        for i in rng.permutation(len(modelos)):
            versiones = por_modelo[modelos[i]]
            if en_desarrollo <= en_prueba:
                desarrollo += versiones
                en_desarrollo += len(versiones)
            else:
                prueba += versiones
                en_prueba += len(versiones)
    return sorted(desarrollo), sorted(prueba)


def cargar_division(ruta=SALIDA):
    """Las configuraciones de desarrollo y las de prueba."""
    division = json.loads(Path(ruta).read_text(encoding='utf-8'))
    return division['desarrollo'], division['prueba']


def main(salida=SALIDA):
    if Path(salida).exists():
        sys.exit(f'Ya existe {salida}. El sorteo se hace una sola vez, así que no se pisa.')
    desarrollo, prueba = dividir(deepswe.cargar()[['version', 'modelo']])
    division = dict(semilla=SEMILLA, regla=REGLA, sha256_trials=hashlib.sha256(deepswe.RUTA.read_bytes()).hexdigest(),
                    origen='sorteo', desarrollo=desarrollo, prueba=prueba)
    with open(salida, 'x', encoding='utf-8') as f:
        f.write(json.dumps(division, ensure_ascii=False, indent=2) + '\n')
    print(f'{len(desarrollo)} configuraciones de desarrollo y {len(prueba)} de prueba, en {salida}')


if __name__ == '__main__':
    main()
