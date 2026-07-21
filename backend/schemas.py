from pydantic import BaseModel

class CrearPosteo(BaseModel):
    titulo: str 
    contenido: str 
    

class RespuestaPosteo(BaseModel):    
    titulo: str
    contenido: str

