from Config.db import BASE
from sqlalchemy import Column, String, BigInteger, Text, Integer, DateTime, DECIMAL
from datetime import datetime

class IntranetControlInformacionMercadeoModel(BASE):

    __tablename__= "intranet_control_informacion_mercadeo"
    
    id = Column(BigInteger, primary_key=True)
    evento = Column(Text, nullable=True)
    nombre = Column(Text, nullable=True)
    celular = Column(String(15), nullable=True)
    correo = Column(String(100), nullable=True)
    empresa = Column(Text, nullable=True)
    ciudad = Column(String(100), nullable=True)
    cargo = Column(Text, nullable=True)
    coordinacion = Column(Text, nullable=True)
    oportunidad = Column(DECIMAL(15,2), nullable=True, default=0)
    monto_cotizado = Column(DECIMAL(15,2), nullable=True, default=0)
    facturado = Column(DECIMAL(15,2), nullable=True, default=0)
    estado = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.now)

    def __init__(self, data: dict):
        self.evento = data['evento']
        self.nombre = data['nombre']
        self.celular = data['celular']
        self.correo = data['correo']    
        self.empresa = data['empresa']
        self.ciudad = data['ciudad']
        self.cargo = data['cargo']  
        self.coordinacion = data['coordinacion']
        self.oportunidad = data['oportunidad']
        self.monto_cotizado = data['monto_cotizado']
        self.facturado = data['facturado']

    def to_dict(self):
        """Convierte el modelo a diccionario para serialización JSON"""
        return {
            'id': self.id,
            'evento': self.evento,
            'nombre': self.nombre,
            'celular': self.celular,
            'correo': self.correo,
            'empresa': self.empresa,
            'ciudad': self.ciudad,
            'cargo': self.cargo,
            'coordinacion': self.coordinacion,
            'oportunidad': self.oportunidad,
            'monto_cotizado': self.monto_cotizado,
            'facturado': self.facturado,
            'fecha_creacion': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
