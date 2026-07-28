from pydantic import BaseModel
from fastapi_users import schemas
import uuid

class CrearPosteo(BaseModel):
    titulo: str 
    contenido: str 
    

class RespuestaPosteo(BaseModel):    
    titulo: str
    contenido: str

class LeerPosteo(schemas.BaseUser[uuid.UUID]):
    pass

class CrearUsuario(schemas.BaseUserCreate):
    pass

class LeerUsuario(schemas.BaseUser[uuid.UUID]):
    pass

class ActualizarUsuario(schemas.BaseUserUpdate):
    pass
    

