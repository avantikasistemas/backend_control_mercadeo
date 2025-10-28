from pydantic import BaseModel, Field
from typing import Optional

class ProcesarExcelSchema(BaseModel):
    archivo: str = Field(..., description="Archivo Excel codificado en base64")
    nombre_archivo: Optional[str] = Field(default="archivo.xlsx", description="Nombre del archivo Excel")
    
    class Config:
        json_schema_extra = {
            "example": {
                "archivo": "UEsDBBQABgAIAAAAIQBi7p1o...",
                "nombre_archivo": "datos_mercadeo.xlsx"
            }
        }
