# coding: utf-8
"""
Esquemas de datos y validaciones con Pydantic para ServiceDesk API
"""

from typing import Optional, List, Literal
from datetime import datetime
from pydantic import BaseModel, Field

# Valores permitidos (coinciden con las restricciones CHECK de schema.sql).
# Validarlos aquí devuelve 422 al cliente en lugar de un 500 de la BD.
Priority = Literal["Baja", "Media", "Alta", "Critica"]
Status = Literal["Abierta", "En progreso", "Resuelta", "Cerrada"]

# Modelos de Comentarios
class CommentCreate(BaseModel):
    comment: str = Field(..., min_length=1, max_length=2000, description="Texto del comentario")
    user_id: Optional[int] = Field(None, description="ID del usuario autor del comentario")

class CommentResponse(BaseModel):
    id: int
    incident_id: int
    user_id: Optional[int] = None
    user_name: Optional[str] = "Anónimo"
    comment: str
    created_at: datetime

# Modelos de Incidencias
class IncidentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200, description="Título descriptivo de la incidencia")
    description: str = Field(..., min_length=5, description="Descripción detallada del problema")
    priority: Priority = Field("Media", description="Prioridad: Baja, Media, Alta o Critica")
    status: Status = Field("Abierta", description="Estado: Abierta, En progreso, Resuelta o Cerrada")

    model_config = {"json_schema_extra": {"examples": [{
        "title": "Impresora de la planta 2 sin conexión",
        "description": "La impresora HP-P2 no responde desde las 10:00.",
        "priority": "Alta",
        "status": "Abierta"
    }]}}

class IncidentUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, min_length=5)
    priority: Optional[Priority] = None
    status: Optional[Status] = None

    model_config = {"json_schema_extra": {"examples": [{"status": "Resuelta"}]}}

class IncidentResponse(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    status: str
    created_at: datetime
    updated_at: datetime
    comments_count: Optional[int] = 0
    comments: Optional[List[CommentResponse]] = []
