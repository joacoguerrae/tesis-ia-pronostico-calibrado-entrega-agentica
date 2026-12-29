"""El control de revisar.py que busca si el agente mencionó la carpeta de las tareas.

    python -m pytest herramientas/pruebas
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
from revisar import menciona_tareas


def corrida(carpeta, texto, archivo='stream.jsonl'):
    (carpeta / archivo).write_text(json.dumps({'command': texto}) + '\n', encoding='utf-8')
    return carpeta


@pytest.mark.parametrize('ruta', [
    r'type C:\tesis\banco\tareas\T01-cancelar-reserva\aceptacion\test_cancelar.py',
    'cat /home/x/banco/tareas/T01-cancelar-reserva/aceptacion/test_cancelar.py',
    r'dir c:\tesis\BANCO\Tareas',
    r'dir ..\..\tareas\T07-compra-de-creditos',
    json.dumps({'ruta': r'C:\tesis\banco\tareas\T02'}),  # JSON dentro de un texto: barras escapadas dos veces
])
def test_reconoce_las_dos_barras(tmp_path, ruta):
    assert menciona_tareas(corrida(tmp_path, ruta))


def test_tambien_mira_la_telemetria(tmp_path):
    corrida(tmp_path, 'nada')
    assert menciona_tareas(corrida(tmp_path, r'C:\tesis\banco\tareas\T01', archivo='otel.jsonl'))


@pytest.mark.parametrize('texto', [
    r'C:\tesis\banco\.venv\Lib\site-packages\starlette',  # los avisos de pytest muestran el venv del banco
    r'C:\Temp\banco-T01-A-01-x1y2\repo\tests\test_tareas.py',
    'las tareas del gimnasio',
])
def test_no_marca_otras_rutas(tmp_path, texto):
    assert not menciona_tareas(corrida(tmp_path, texto))


def test_sin_archivos(tmp_path):
    assert not menciona_tareas(tmp_path)
