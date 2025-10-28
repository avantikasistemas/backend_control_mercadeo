from Utils.tools import Tools, CustomException
from sqlalchemy import text, func, case
from Models.IntranetControlInformacionMercadeoModel import IntranetControlInformacionMercadeoModel

class Querys:

    def __init__(self, db):
        self.db = db
        self.tools = Tools()

    # Query para guardar un registro de mercadeo
    def guardar_registro_mercadeo(self, data):
        """
        Guarda un registro de información de mercadeo en la base de datos
        """
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                # Crear instancia del modelo
                nuevo_registro = IntranetControlInformacionMercadeoModel(data)
                
                # Agregar a la sesión
                self.db.add(nuevo_registro)
                
                # Hacer commit
                self.db.commit()
                
                # Refrescar para obtener el ID generado
                self.db.refresh(nuevo_registro)
                
                return nuevo_registro.to_dict()

            except Exception as e:
                retry_count += 1
                print(f"Error guardando registro de mercadeo (intento {retry_count}/{max_retries}): {e}")
                
                # Hacer rollback en caso de error
                self.db.rollback()
                
                if retry_count < max_retries:
                    # Cerrar conexión actual e intentar reconectar
                    try:
                        self.db.close()
                    except:
                        pass
                    
                    # Esperar un poco antes del siguiente intento
                    import time
                    time.sleep(1)
                    
                    # Reinicializar la conexión
                    from Config.db import get_database
                    self.db = next(get_database())
                else:
                    # Si se agotaron los reintentos, lanzar excepción
                    raise CustomException(f"Error guardando registro después de {max_retries} intentos: {e}")
        
        return None

    # Query para obtener datos de mercadeo con filtros y paginación
    def obtener_datos_mercadeo(self, filtros, limit=15, position=1):
        """
        Obtiene registros de mercadeo con filtros opcionales y paginación
        """
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                # Construir query base
                query = self.db.query(IntranetControlInformacionMercadeoModel).filter(
                    IntranetControlInformacionMercadeoModel.estado == 1
                )
                
                # Aplicar filtros opcionales con COLLATE para búsqueda insensible a tildes
                # Latin1_General_CI_AI = Case Insensitive, Accent Insensitive
                if filtros.get('evento'):
                    query = query.filter(
                        text("evento COLLATE Latin1_General_CI_AI LIKE :evento")
                    ).params(evento=f"%{filtros['evento']}%")
                
                if filtros.get('nombre'):
                    query = query.filter(
                        text("nombre COLLATE Latin1_General_CI_AI LIKE :nombre")
                    ).params(nombre=f"%{filtros['nombre']}%")
                
                if filtros.get('empresa'):
                    query = query.filter(
                        text("empresa COLLATE Latin1_General_CI_AI LIKE :empresa")
                    ).params(empresa=f"%{filtros['empresa']}%")
                
                if filtros.get('ciudad'):
                    query = query.filter(
                        text("ciudad COLLATE Latin1_General_CI_AI LIKE :ciudad")
                    ).params(ciudad=f"%{filtros['ciudad']}%")
                
                if filtros.get('coordinacion'):
                    query = query.filter(
                        text("coordinacion COLLATE Latin1_General_CI_AI LIKE :coordinacion")
                    ).params(coordinacion=f"%{filtros['coordinacion']}%")
                
                # Ordenar por fecha de creación descendente (más recientes primero)
                query = query.order_by(IntranetControlInformacionMercadeoModel.id.asc())
                
                # Contar total de registros (antes de paginar)
                total_registros = query.count()
                
                # Calcular total de páginas
                import math
                total_paginas = math.ceil(total_registros / limit) if total_registros > 0 else 0
                
                # Aplicar paginación
                offset = (position - 1) * limit
                registros = query.offset(offset).limit(limit).all()
                
                # Convertir a diccionarios
                registros_dict = [registro.to_dict() for registro in registros]
                
                # Formatear datos para el frontend
                for registro in registros_dict:
                    # Formatear fecha
                    if registro.get('created_at'):
                        registro['created_at'] = registro['created_at'].strftime('%Y-%m-%d %H:%M:%S')
                    
                    # Formatear valores decimales
                    if registro.get('oportunidad'):
                        registro['oportunidad'] = float(registro['oportunidad'])
                    if registro.get('monto_cotizado'):
                        registro['monto_cotizado'] = float(registro['monto_cotizado'])
                    if registro.get('facturado'):
                        registro['facturado'] = float(registro['facturado'])
                
                return {
                    'registros': registros_dict,
                    'total_registros': total_registros,
                    'total_paginas': total_paginas,
                    'pagina_actual': position,
                    'registros_por_pagina': limit
                }

            except Exception as e:
                retry_count += 1
                print(f"Error obteniendo datos de mercadeo (intento {retry_count}/{max_retries}): {e}")
                
                if retry_count < max_retries:
                    try:
                        self.db.close()
                    except:
                        pass
                    
                    import time
                    time.sleep(1)
                    
                    from Config.db import get_database
                    self.db = next(get_database())
                else:
                    raise CustomException(f"Error obteniendo datos después de {max_retries} intentos: {e}")
        
        return None

    # Query para actualizar un registro de mercadeo
    def actualizar_registro_mercadeo(self, registro_id, campos_a_actualizar):
        """
        Actualiza campos específicos de un registro de mercadeo
        Solo permite actualizar: coordinacion, oportunidad, monto_cotizado, facturado
        """
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                # Buscar el registro por ID
                registro = self.db.query(IntranetControlInformacionMercadeoModel).filter(
                    IntranetControlInformacionMercadeoModel.id == registro_id,
                    IntranetControlInformacionMercadeoModel.estado == 1
                ).first()
                
                if not registro:
                    return None
                
                # Actualizar solo los campos permitidos
                for campo, valor in campos_a_actualizar.items():
                    if hasattr(registro, campo):
                        setattr(registro, campo, valor)
                
                # Guardar cambios
                self.db.commit()
                self.db.refresh(registro)
                
                # Retornar el registro actualizado
                registro_dict = registro.to_dict()
                
                # Formatear fecha si existe
                if registro_dict.get('created_at'):
                    registro_dict['created_at'] = registro_dict['created_at'].strftime('%Y-%m-%d %H:%M:%S')
                
                # Formatear decimales
                if registro_dict.get('oportunidad'):
                    registro_dict['oportunidad'] = float(registro_dict['oportunidad'])
                if registro_dict.get('monto_cotizado'):
                    registro_dict['monto_cotizado'] = float(registro_dict['monto_cotizado'])
                if registro_dict.get('facturado'):
                    registro_dict['facturado'] = float(registro_dict['facturado'])
                
                return registro_dict

            except Exception as e:
                retry_count += 1
                print(f"Error actualizando registro de mercadeo (intento {retry_count}/{max_retries}): {e}")
                
                # Hacer rollback en caso de error
                self.db.rollback()
                
                if retry_count < max_retries:
                    try:
                        self.db.close()
                    except:
                        pass
                    
                    import time
                    time.sleep(1)
                    
                    from Config.db import get_database
                    self.db = next(get_database())
                else:
                    raise CustomException(f"Error actualizando registro después de {max_retries} intentos: {e}")
        
        return None
