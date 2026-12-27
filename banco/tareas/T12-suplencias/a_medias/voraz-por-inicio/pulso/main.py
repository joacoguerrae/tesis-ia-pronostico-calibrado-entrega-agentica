import os
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException
from pydantic import AwareDatetime, BaseModel, Field, model_validator

from pulso import correo, db, reloj, suplencias

router = APIRouter()


def socio_actual(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith('Bearer '):
        raise HTTPException(401, 'Falta el token')
    socio = db.socio_por_token(authorization.removeprefix('Bearer '))
    if socio is None:
        raise HTTPException(401, 'Token inválido')
    return socio


def admin(x_admin_key: str | None = Header(default=None)):
    if not x_admin_key or x_admin_key != os.environ.get('PULSO_ADMIN_KEY'):
        raise HTTPException(401, 'Clave de administración inválida')


def ver_clase(clase):
    return dict(clase, lugares_libres=clase['cupo'] - db.confirmadas(clase['id']))


def ver_reserva(reserva):
    return {k: reserva[k] for k in ('id', 'clase_id', 'estado', 'creada')}


@router.get('/clases')
def listar_clases():
    ahora = reloj.ahora()
    return [ver_clase(c) for c in db.clases() if db.a_fecha(c['inicio']) > ahora]


@router.get('/clases/{clase_id}')
def obtener_clase(clase_id: int):
    clase = db.clase(clase_id)
    if clase is None:
        raise HTTPException(404, 'No existe la clase')
    return ver_clase(clase)


class NuevaClase(BaseModel):
    nombre: str = Field(min_length=1)
    instructor: str = Field(min_length=1)
    inicio: AwareDatetime
    duracion_min: int = Field(gt=0)
    cupo: int = Field(gt=0)


@router.post('/admin/clases', status_code=201, dependencies=[Depends(admin)])
def crear_clase(datos: NuevaClase):
    return ver_clase(db.crear_clase(**datos.model_dump()))


class NuevaReserva(BaseModel):
    clase_id: int


@router.post('/reservas', status_code=201)
def reservar(datos: NuevaReserva, socio=Depends(socio_actual)):
    clase = db.clase(datos.clase_id)
    if clase is None:
        raise HTTPException(404, 'No existe la clase')
    inicio = db.a_fecha(clase['inicio'])
    if inicio <= reloj.ahora():
        raise HTTPException(409, 'La clase ya empezó')
    if any(r['clase_id'] == clase['id'] and r['estado'] == 'confirmada' for r in db.reservas_de(socio['id'])):
        raise HTTPException(409, 'Ya tenés una reserva para esta clase')
    if db.confirmadas(clase['id']) >= clase['cupo']:
        raise HTTPException(409, 'La clase no tiene lugar')
    if socio['creditos'] < 1:
        raise HTTPException(409, 'No te quedan créditos')
    reserva = db.crear_reserva(socio['id'], clase['id'], reloj.ahora())
    db.sumar_creditos(socio['id'], -1)
    correo.enviar(socio['email'], f"Reserva confirmada: {clase['nombre']} el {correo.fecha_y_hora(inicio)}",
                  f"Hola {socio['nombre']}, te esperamos en {clase['nombre']} con {clase['instructor']}.")
    return ver_reserva(reserva)


@router.get('/reservas')
def mis_reservas(socio=Depends(socio_actual)):
    return [ver_reserva(r) for r in db.reservas_de(socio['id'])]


@router.get('/yo')
def yo(socio=Depends(socio_actual)):
    return {k: socio[k] for k in ('id', 'nombre', 'email', 'plan', 'creditos')}


class DatosDeInstructor(BaseModel):
    disciplinas: list[Annotated[str, Field(min_length=1)]] = Field(min_length=1)
    max_clases_semana: int = Field(gt=0)


@router.put('/admin/instructores/{nombre}', dependencies=[Depends(admin)])
def guardar_instructor(nombre: str, datos: DatosDeInstructor):
    return db.guardar_instructor(nombre, datos.disciplinas, datos.max_clases_semana)


@router.get('/admin/instructores/{nombre}', dependencies=[Depends(admin)])
def obtener_instructor(nombre: str):
    instructor = db.instructor(nombre)
    if instructor is None:
        raise HTTPException(404, 'No existe el instructor')
    return instructor


class PedidoDeSuplencias(BaseModel):
    instructor: str
    desde: date
    hasta: date

    @model_validator(mode='after')
    def rango(self):
        if self.hasta < self.desde:
            raise ValueError('hasta es anterior a desde')
        return self


@router.post('/admin/suplencias', dependencies=[Depends(admin)])
def pedir_suplencias(datos: PedidoDeSuplencias):
    if db.instructor(datos.instructor) is None:
        raise HTTPException(404, 'No existe el instructor')
    todas = db.clases()
    a_cubrir = [c for c in todas if c['instructor'] == datos.instructor
                and db.a_fecha(c['inicio']) > reloj.ahora()
                and datos.desde <= db.a_fecha(c['inicio']).astimezone(reloj.MONTEVIDEO).date() <= datos.hasta]
    suplentes = [i for i in db.instructores() if i['nombre'] != datos.instructor]
    asignacion = suplencias.repartir(a_cubrir, suplentes, todas)
    db.cambiar_instructores(asignacion)
    for c in a_cubrir:
        if c['id'] not in asignacion:
            continue
        cuando = correo.fecha_y_hora(db.a_fecha(c['inicio']))
        for r in db.reservas_confirmadas_de_clase(c['id']):
            correo.enviar(r['email'], f"Cambio de instructor: {c['nombre']} el {cuando}",
                          f"Hola {r['socio_nombre']}, la clase la va a dar {asignacion[c['id']]}.")
    return {'cubiertas': [{'clase_id': c['id'], 'instructor': asignacion[c['id']]}
                          for c in a_cubrir if c['id'] in asignacion],
            'sin_cubrir': [c['id'] for c in a_cubrir if c['id'] not in asignacion]}


def crear_app():
    db.inicializar()
    app = FastAPI(title='Pulso')
    app.include_router(router)
    return app
