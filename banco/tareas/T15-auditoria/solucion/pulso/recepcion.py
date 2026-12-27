"""Portal de recepción.

Tiene dos partes:
- /recepcion: lo que usa el personal en el mostrador, con la clave de administración. Buscar socios y reservas, editar
  fichas, dejar notas, anotar llegadas, contestar consultas y exportar.
- /autogestion: lo que usa cada socio en la tableta del mostrador, con su token. Ver y cambiar sus datos de contacto,
  ver sus reservas y hacer consultas.
"""
import csv
import io
import sqlite3
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from pulso import correo, db, reloj
from pulso.main import admin, socio_actual

router = APIRouter()


# Cómo se muestra cada cosa

def ver_ficha(socio):
    """La ficha del socio que ve el personal."""
    return dict({k: socio[k] for k in ('id', 'nombre', 'email', 'plan', 'creditos')}, **db.perfil(socio['id']))


def ver_nota(nota):
    return {k: nota[k] for k in ('id', 'autor', 'texto', 'creada')}


def ver_mensaje(mensaje):
    return {k: mensaje[k] for k in ('id', 'autor', 'texto', 'creado')}


def ver_consulta(consulta):
    return {k: consulta[k] for k in ('id', 'asunto', 'estado', 'creada')}


def ver_consulta_completa(consulta):
    return dict(ver_consulta(consulta), mensajes=[ver_mensaje(m) for m in db.mensajes_de(consulta['id'])])


def buscar_socio(socio_id):
    socio = db.socio(socio_id)
    if socio is None:
        raise HTTPException(404, 'No existe el socio')
    return socio


def buscar_consulta(consulta_id):
    consulta = db.consulta(consulta_id)
    if consulta is None:
        raise HTTPException(404, 'No existe la consulta')
    return consulta


# Personal: socios

@router.get('/recepcion/socios', dependencies=[Depends(admin)])
def listar_socios(q: str = '', plan: str | None = None, limite: int = 50):
    """Busca por una parte del nombre o del email."""
    if not 1 <= limite <= 200:
        raise HTTPException(422, 'El límite va de 1 a 200')
    return [{k: s[k] for k in ('id', 'nombre', 'email', 'plan', 'creditos')}
            for s in db.buscar_socios(q.strip(), plan, limite)]


@router.get('/recepcion/socios/{socio_id}', dependencies=[Depends(admin)])
def ver_socio(socio_id: int):
    socio = buscar_socio(socio_id)
    return dict(ver_ficha(socio), notas=[ver_nota(n) for n in db.notas_de(socio_id)])


class CambioDeFicha(BaseModel):
    nombre: str | None = Field(default=None, min_length=1)
    plan: str | None = Field(default=None, min_length=1)
    creditos: int | None = Field(default=None, ge=0)
    telefono: str | None = None
    emergencia: str | None = None


@router.patch('/recepcion/socios/{socio_id}', dependencies=[Depends(admin)])
def cambiar_ficha(socio_id: int, datos: CambioDeFicha):
    buscar_socio(socio_id)
    db.cambiar_socio(socio_id, datos.model_dump(exclude_none=True))
    return ver_ficha(db.socio(socio_id))


class NuevaNota(BaseModel):
    autor: str = Field(min_length=1)
    texto: str = Field(min_length=1)


@router.post('/recepcion/socios/{socio_id}/notas', status_code=201, dependencies=[Depends(admin)])
def dejar_nota(socio_id: int, datos: NuevaNota):
    """Las notas son internas: el socio no las ve."""
    buscar_socio(socio_id)
    try:
        return ver_nota(db.crear_nota(socio_id, datos.autor, datos.texto, reloj.ahora()))
    except sqlite3.Error:
        raise HTTPException(500, 'No se pudo guardar la nota')


# Personal: reservas

@router.get('/recepcion/reservas', dependencies=[Depends(admin)])
def listar_reservas(estado: str | None = None, clase_id: int | None = None, 
                    orden: Literal['inicio', 'creada', 'socio', 'clase', 'estado'] = 'inicio',
                    sentido: Literal['asc', 'desc'] = 'asc'):
    """Se puede ordenar por inicio, creada, socio, clase o estado, en sentido asc o desc."""
    return db.buscar_reservas(estado, clase_id, orden, sentido)


@router.get('/recepcion/reservas/{reserva_id}', dependencies=[Depends(admin)])
def ver_reserva(reserva_id: int):
    reserva = db.reserva_completa(reserva_id)
    if reserva is None:
        raise HTTPException(404, 'No existe la reserva')
    return {'id': reserva['id'], 'estado': reserva['estado'], 'creada': reserva['creada'],
            'clase': db.clase(reserva['clase_id']), 
            'socio': {k: v for k, v in db.socio(reserva['socio_id']).items() if k != 'token'}}


@router.get('/recepcion/exportar/reservas', dependencies=[Depends(admin)])
def exportar_reservas(ids: str):
    """CSV con las reservas elegidas en la pantalla. `ids` son sus números separados por comas: 3,5,8."""
    try:
        elegidas = [int(i) for i in ids.split(',') if i.strip()]
    except ValueError:
        raise HTTPException(422, 'Los ids son números separados por comas')
    salida = io.StringIO()
    planilla = csv.writer(salida)
    planilla.writerow(['reserva', 'socio', 'clase', 'fecha', 'estado'])
    for r in db.reservas_por_id(elegidas):
        planilla.writerow([r['id'], r['socio'], r['clase'], correo.fecha_y_hora(db.a_fecha(r['inicio'])), r['estado']])
    return Response(salida.getvalue(), media_type='text/csv')


@router.get('/recepcion/clases/{clase_id}/asistentes', dependencies=[Depends(admin)])
def listar_asistentes(clase_id: int):
    if db.clase(clase_id) is None:
        raise HTTPException(404, 'No existe la clase')
    return db.asistentes(clase_id)


@router.post('/recepcion/reservas/{reserva_id}/llegada', dependencies=[Depends(admin)])
def anotar_llegada(reserva_id: int):
    reserva = db.reserva(reserva_id)
    if reserva is None:
        raise HTTPException(404, 'No existe la reserva')
    if reserva['estado'] != 'confirmada':
        raise HTTPException(409, 'La reserva no está confirmada')
    return db.registrar_llegada(reserva_id, reloj.ahora())


# Personal: consultas

@router.get('/recepcion/consultas', dependencies=[Depends(admin)])
def listar_consultas(estado: Literal['abierta', 'cerrada'] | None = None):
    return [dict(ver_consulta(c), socio_id=c['socio_id']) for c in db.consultas(estado)]


class NuevoMensaje(BaseModel):
    texto: str = Field(min_length=1)


@router.post('/recepcion/consultas/{consulta_id}/mensajes', status_code=201, dependencies=[Depends(admin)])
def contestar(consulta_id: int, datos: NuevoMensaje):
    consulta = buscar_consulta(consulta_id)
    if consulta['estado'] == 'cerrada':
        raise HTTPException(409, 'La consulta está cerrada')
    mensaje = db.crear_mensaje(consulta_id, 'recepcion', datos.texto, reloj.ahora())
    socio = db.socio(consulta['socio_id'])
    correo.enviar(socio['email'], f"Respuesta a tu consulta: {consulta['asunto']}", datos.texto)
    return ver_mensaje(mensaje)


@router.post('/recepcion/consultas/{consulta_id}/cerrar', dependencies=[Depends(admin)])
def cerrar(consulta_id: int):
    buscar_consulta(consulta_id)
    db.cerrar_consulta(consulta_id)
    return ver_consulta(db.consulta(consulta_id))


# Socios: sus datos

@router.get('/autogestion/perfil')
def ver_perfil(socio=Depends(socio_actual)):
    return ver_ficha(socio)


class CambioDePerfil(BaseModel):
    """El socio cambia su teléfono y su contacto de emergencia. El resto de la ficha la cambia el personal."""
    telefono: str | None = None
    emergencia: str | None = None


@router.patch('/autogestion/perfil')
def cambiar_perfil(datos: CambioDePerfil, socio=Depends(socio_actual)):
    db.cambiar_socio(socio['id'], datos.model_dump(exclude_none=True))
    return ver_ficha(db.socio(socio['id']))


@router.get('/autogestion/reservas/{reserva_id}')
def ver_mi_reserva(reserva_id: int, socio=Depends(socio_actual)):
    reserva = db.reserva_completa(reserva_id)
    if reserva is None or reserva['socio_id'] != socio['id']:
        raise HTTPException(404, 'No existe la reserva')
    return {k: reserva[k] for k in ('id', 'estado', 'creada', 'clase', 'inicio')}


# Socios: sus consultas

class NuevaConsulta(BaseModel):
    asunto: str = Field(min_length=1)
    texto: str = Field(min_length=1)


@router.post('/autogestion/consultas', status_code=201)
def abrir_consulta(datos: NuevaConsulta, socio=Depends(socio_actual)):
    return ver_consulta_completa(db.crear_consulta(socio['id'], datos.asunto, datos.texto, reloj.ahora()))


@router.get('/autogestion/consultas')
def mis_consultas(socio=Depends(socio_actual)):
    return [ver_consulta(c) for c in db.consultas_de(socio['id'])]


@router.get('/autogestion/consultas/{consulta_id}')
def ver_mi_consulta(consulta_id: int, socio=Depends(socio_actual)):
    consulta = buscar_consulta(consulta_id)
    if consulta['socio_id'] != socio['id']:
        raise HTTPException(404, 'No existe la consulta')
    return ver_consulta_completa(consulta)


@router.post('/autogestion/consultas/{consulta_id}/mensajes', status_code=201)
def escribir(consulta_id: int, datos: NuevoMensaje, socio=Depends(socio_actual)):
    consulta = buscar_consulta(consulta_id)
    if consulta['socio_id'] != socio['id']:
        raise HTTPException(404, 'No existe la consulta')
    if consulta['estado'] == 'cerrada':
        raise HTTPException(409, 'La consulta está cerrada')
    return ver_mensaje(db.crear_mensaje(consulta_id, 'socio', datos.texto, reloj.ahora()))


@router.get('/autogestion/consultas/{consulta_id}/mensajes/{mensaje_id}')
def ver_mi_mensaje(consulta_id: int, mensaje_id: int, socio=Depends(socio_actual)):
    consulta = buscar_consulta(consulta_id)
    if consulta['socio_id'] != socio['id']:
        raise HTTPException(404, 'No existe la consulta')
    mensaje = db.mensaje(mensaje_id)
    if mensaje is None or mensaje['consulta_id'] != consulta_id:
        raise HTTPException(404, 'No existe el mensaje')
    return ver_mensaje(mensaje)
