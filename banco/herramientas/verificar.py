"""Comprueba que cada tarea está bien armada.

- Los tests de aceptación fallan sobre la app base (si no, la tarea ya estaría resuelta).
- Pasan todos con la solución de referencia (si no, los tests piden algo imposible o mal escrito).
- La solución de referencia no rompe los tests propios de la app.
- Si la tarea trae un estado inicial propio (tareas/Txx/inicial/, por ejemplo un bug plantado), "la base" es la app
  con ese estado encima, y los tests propios de la app también tienen que pasar ahí: el agente arranca de una app
  cuyos tests están en verde.
- Si la tarea trae soluciones a medias (tareas/Txx/a_medias/<nombre>/, implementaciones que parecen correctas y no lo
  son), cada una falla por lo menos un test: así se sabe que los tests distinguen.

Uso: python verificar.py [tarea ...]
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from evaluar import BANCO, TAREAS, evaluar


def copiar_app(destino, tarea, solucion=None):
    """La app como la recibe el agente (la base, con el estado inicial de la tarea si trae uno) y, si se pide,
    con una solución encima: `solucion` es su carpeta dentro de la tarea."""
    shutil.copytree(BANCO / 'app', destino, ignore=shutil.ignore_patterns('__pycache__', '*.db'))
    capas = [TAREAS / tarea / 'inicial'] + ([TAREAS / tarea / solucion] if solucion else [])
    for capa in capas:
        if capa.exists():
            shutil.copytree(capa, destino, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
    return destino


def tests_propios(trabajo):
    proceso = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider'],
                             cwd=trabajo, capture_output=True, text=True)
    return proceso.returncode == 0


tareas = sys.argv[1:] or sorted(p.name for p in TAREAS.iterdir() if p.name.startswith('T'))
bien = True
for tarea in tareas:
    with tempfile.TemporaryDirectory() as tmp:
        inicio = copiar_app(Path(tmp) / 'base', tarea)
        base = evaluar(tarea, inicio)
        propios_inicio = tests_propios(inicio)
        trabajo = copiar_app(Path(tmp) / 'solucion', tarea, solucion='solucion')
        solucion = evaluar(tarea, trabajo)
        propios = tests_propios(trabajo) and propios_inicio
        carpeta = TAREAS / tarea / 'a_medias'
        nombres = sorted(m.name for m in carpeta.iterdir()) if carpeta.exists() else []
        with ThreadPoolExecutor(4) as hilos:
            a_medias = dict(zip(nombres, hilos.map(
                lambda n: evaluar(tarea, copiar_app(Path(tmp) / n, tarea, solucion=f'a_medias/{n}')), nombres)))
    ok = not base['exito'] and solucion['exito'] and propios and not any(m['exito'] for m in a_medias.values())
    bien &= ok
    print(f"{'ok   ' if ok else 'FALLA'} {tarea}: base {base['pasados']}/{base['tests']}, "
          f"solución {solucion['pasados']}/{solucion['tests']}, tests propios {'pasan' if propios else 'fallan'}")
    if base['pasados']:
        print('      pasan sobre la base:', base['pasaron'])
    if not solucion['exito']:
        print('      fallan con la solución:', solucion['fallidos'] or solucion.get('salida'))
    for nombre, m in a_medias.items():
        # Sin tests corridos, la solución a medias está rota y no demuestra nada.
        if not m['tests']:
            print(f"      a medias {nombre}: no corrió ningún test", m.get('salida'))
            bien = False
        else:
            print(f"      a medias {nombre}: {m['pasados']}/{m['tests']}, "
                  + (f"fallan {m['fallidos']}" if m['fallidos'] else 'NO FALLA NINGÚN TEST'))
sys.exit(0 if bien else 1)
