from Utils.tools import Tools, CustomException
from Utils.querys import Querys
import base64
import pandas as pd
import io

class Mercadeo:

    def __init__(self, db):
        self.db = db
        self.tools = Tools()
        self.querys = Querys(self.db)

    # Función para corregir problemas de encoding en textos
    def corregir_encoding(self, texto):
        """
        Corrige problemas de codificación en textos.
        Convierte caracteres mal codificados (como SÃ¡nchez) a su forma correcta (Sánchez)
        """
        if not texto or not isinstance(texto, str):
            return texto
        
        try:
            # Intentar corregir si el texto fue codificado como latin1 pero leído como utf8
            # Esto corrige casos como "SÃ¡nchez" -> "Sánchez"
            texto_corregido = texto.encode('latin1').decode('utf8')
            return texto_corregido
        except (UnicodeDecodeError, UnicodeEncodeError, AttributeError):
            # Si falla la conversión, devolver el texto original
            return texto

    # Función para procesar archivo Excel y guardar en BD
    def procesar_excel(self, data):
        """
        Procesa un archivo Excel en base64 y guarda los registros en la base de datos
        """
        try:
            # Validar que se reciba el archivo
            if not data.get('archivo'):
                return self.tools.output(400, "No se recibió el archivo.", {})
            
            archivo_base64 = data.get('archivo')
            nombre_archivo = data.get('nombre_archivo', 'archivo.xlsx')
            
            # Validar extensión del archivo
            extensiones_permitidas = ['.xls', '.xlsx']
            extension = '.' + nombre_archivo.split('.')[-1].lower() if '.' in nombre_archivo else ''
            
            if extension not in extensiones_permitidas:
                return self.tools.output(
                    400, 
                    f"Formato de archivo no permitido. Solo se aceptan archivos Excel (.xls o .xlsx). Recibido: {extension or 'sin extensión'}", 
                    {}
                )
            
            # Decodificar el archivo base64
            try:
                archivo_bytes = base64.b64decode(archivo_base64)
            except Exception as e:
                return self.tools.output(400, f"Error al decodificar el archivo: {str(e)}", {})
            
            # Leer el archivo Excel con pandas
            try:
                df = pd.read_excel(io.BytesIO(archivo_bytes))
            except Exception as e:
                return self.tools.output(
                    400, 
                    f"Error al leer el archivo Excel. Verifique que sea un archivo válido. Error: {str(e)}", 
                    {}
                )
            
            # Validar que el archivo no esté vacío
            if df.empty:
                return self.tools.output(400, "El archivo Excel está vacío.", {})
            
            # Validar columnas requeridas
            columnas_requeridas = [
                'evento', 'nombre', 'celular', 'correo', 'empresa', 
                'ciudad', 'cargo', 'coordinacion', 'oportunidad', 
                'monto_cotizado', 'facturado'
            ]
            
            # Normalizar nombres de columnas (minúsculas y sin espacios)
            df.columns = df.columns.str.lower().str.strip().str.replace(' ', '_')
            
            columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
            if columnas_faltantes:
                return self.tools.output(
                    400, 
                    f"Faltan las siguientes columnas en el archivo: {', '.join(columnas_faltantes)}", 
                    {}
                )
            
            # Procesar cada fila y guardar en la BD
            registros_guardados = 0
            registros_con_error = 0
            errores = []
            
            for index, row in df.iterrows():
                try:
                    # Preparar datos para guardar - aplicando corrección de encoding a campos de texto
                    registro_data = {
                        'evento': self.corregir_encoding(str(row['evento'])) if pd.notna(row['evento']) else None,
                        'nombre': self.corregir_encoding(str(row['nombre'])) if pd.notna(row['nombre']) else None,
                        'celular': self.corregir_encoding(str(row['celular'])) if pd.notna(row['celular']) else None,
                        'correo': self.corregir_encoding(str(row['correo'])) if pd.notna(row['correo']) else None,
                        'empresa': self.corregir_encoding(str(row['empresa'])) if pd.notna(row['empresa']) else None,
                        'ciudad': self.corregir_encoding(str(row['ciudad'])) if pd.notna(row['ciudad']) else None,
                        'cargo': self.corregir_encoding(str(row['cargo'])) if pd.notna(row['cargo']) else None,
                        'coordinacion': self.corregir_encoding(str(row['coordinacion'])) if pd.notna(row['coordinacion']) else None,
                        'oportunidad': float(row['oportunidad']) if pd.notna(row['oportunidad']) else 0,
                        'monto_cotizado': float(row['monto_cotizado']) if pd.notna(row['monto_cotizado']) else 0,
                        'facturado': float(row['facturado']) if pd.notna(row['facturado']) else 0
                    }
                    
                    # Guardar en la base de datos usando el query
                    resultado = self.querys.guardar_registro_mercadeo(registro_data)
                    
                    if resultado:
                        registros_guardados += 1
                    else:
                        registros_con_error += 1
                        errores.append(f"Fila {index + 2}: Error al guardar")
                        
                except Exception as e:
                    registros_con_error += 1
                    errores.append(f"Fila {index + 2}: {str(e)}")
                    print(f"Error procesando fila {index + 2}: {e}")
            
            # Preparar respuesta
            mensaje = f"Procesamiento completado. Registros guardados: {registros_guardados}"
            if registros_con_error > 0:
                mensaje += f", registros con error: {registros_con_error}"
            
            resultado = {
                'registros_guardados': registros_guardados,
                'registros_con_error': registros_con_error,
                'total_filas': len(df),
                'errores': errores[:10] if errores else []  # Limitar a 10 errores para no sobrecargar
            }
            
            return self.tools.output(200, mensaje, resultado)
                
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            return self.tools.output(500, f"Error procesando archivo Excel: {str(e)}", {})
   
    # Función para cargar datos de mercadeo con filtros y paginación
    def cargar_datos_mercadeo(self, data):
        """
        Obtiene los registros de mercadeo con filtros opcionales y paginación
        Parámetros esperados:
        - evento: filtro por nombre de evento
        - nombre: filtro por nombre de persona
        - empresa: filtro por empresa
        - ciudad: filtro por ciudad
        - coordinacion: filtro por coordinación
        - limit: registros por página (default: 15)
        - position: número de página actual (default: 1)
        """
        try:
            # Obtener parámetros de filtros
            filtros = {
                'evento': data.get('evento'),
                'nombre': data.get('nombre'),
                'empresa': data.get('empresa'),
                'ciudad': data.get('ciudad'),
                'coordinacion': data.get('coordinacion')
            }
            
            # Parámetros de paginación
            limit = int(data.get('limit', 15))
            position = int(data.get('position', 1))
            
            # Validar limit y position
            if limit < 1:
                limit = 15
            if position < 1:
                position = 1
            
            # Obtener datos desde el query
            resultado = self.querys.obtener_datos_mercadeo(filtros, limit, position)
            
            if resultado:
                return self.tools.output(
                    200, 
                    "Datos cargados exitosamente.", 
                    resultado
                )
            else:
                return self.tools.output(
                    200, 
                    "No se encontraron registros.", 
                    {
                        'registros': [],
                        'total_registros': 0,
                        'total_paginas': 0,
                        'pagina_actual': position,
                        'registros_por_pagina': limit
                    }
                )
                
        except Exception as e:
            print(f"Error cargando datos de mercadeo: {e}")
            return self.tools.output(500, f"Error cargando datos de mercadeo: {str(e)}", {})

    # Función para actualizar un registro de mercadeo
    def actualizar_registro_mercadeo(self, data):
        """
        Actualiza campos específicos de un registro de mercadeo
        Campos editables: coordinacion, oportunidad, monto_cotizado, facturado
        """
        try:
            # Validar que se reciba el ID
            registro_id = data.get('id')
            if not registro_id:
                return self.tools.output(400, "El ID del registro es requerido.", {})
            
            # Validar que al menos un campo editable esté presente
            campos_editables = ['coordinacion', 'oportunidad', 'monto_cotizado', 'facturado']
            campos_a_actualizar = {campo: data.get(campo) for campo in campos_editables if campo in data}
            
            if not campos_a_actualizar:
                return self.tools.output(
                    400, 
                    "Debe proporcionar al menos un campo para actualizar (coordinacion, oportunidad, monto_cotizado, facturado).", 
                    {}
                )
            
            # Validar tipos de datos para campos numéricos
            try:
                if 'oportunidad' in campos_a_actualizar:
                    campos_a_actualizar['oportunidad'] = float(campos_a_actualizar['oportunidad']) if campos_a_actualizar['oportunidad'] else 0
                if 'monto_cotizado' in campos_a_actualizar:
                    campos_a_actualizar['monto_cotizado'] = float(campos_a_actualizar['monto_cotizado']) if campos_a_actualizar['monto_cotizado'] else 0
                if 'facturado' in campos_a_actualizar:
                    campos_a_actualizar['facturado'] = float(campos_a_actualizar['facturado']) if campos_a_actualizar['facturado'] else 0
            except ValueError as e:
                return self.tools.output(400, f"Error en formato de valores numéricos: {str(e)}", {})
            
            # Actualizar en la base de datos
            resultado = self.querys.actualizar_registro_mercadeo(registro_id, campos_a_actualizar)
            
            if resultado:
                return self.tools.output(
                    200, 
                    "Registro actualizado exitosamente.", 
                    resultado
                )
            else:
                return self.tools.output(
                    404, 
                    "No se encontró el registro o no se pudo actualizar.", 
                    {}
                )
                
        except Exception as e:
            print(f"Error actualizando registro de mercadeo: {e}")
            return self.tools.output(500, f"Error actualizando registro de mercadeo: {str(e)}", {})
