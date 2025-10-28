from fastapi import APIRouter, Request, Depends
from sqlalchemy.orm import Session
from Class.Mercadeo import Mercadeo
from Utils.decorator import http_decorator
from Config.db import get_db

mercadeo_router = APIRouter()

@mercadeo_router.post('/procesar_excel', tags=["Mercadeo"], response_model=dict)
@http_decorator
def procesar_excel(request: Request, db: Session = Depends(get_db)):
    """Procesa y guarda los datos de un archivo Excel en la base de datos"""
    data = getattr(request.state, "json_data", {})
    response = Mercadeo(db).procesar_excel(data)
    return response

@mercadeo_router.post('/cargar_datos_mercadeo', tags=["Mercadeo"], response_model=dict)
@http_decorator
def cargar_datos_mercadeo(request: Request, db: Session = Depends(get_db)):
    """Obtiene los datos de mercadeo con filtros y paginación"""
    data = getattr(request.state, "json_data", {})
    response = Mercadeo(db).cargar_datos_mercadeo(data)
    return response

@mercadeo_router.post('/actualizar_registro_mercadeo', tags=["Mercadeo"], response_model=dict)
@http_decorator
def actualizar_registro_mercadeo(request: Request, db: Session = Depends(get_db)):
    """Actualiza campos específicos de un registro de mercadeo (coordinacion, oportunidad, monto_cotizado, facturado)"""
    data = getattr(request.state, "json_data", {})
    response = Mercadeo(db).actualizar_registro_mercadeo(data)
    return response
