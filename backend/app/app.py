from fastapi import FastAPI, Form, HTTPException, File, UploadFile, Depends
from sqlalchemy import select
from schemas import RespuestaPosteo, CrearUsuario, ActualizarUsuario, LeerUsuario
from db import Posteo, get_async_session, create_db_and_tables
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

import os
from .imagenes import imagekit
import shutil
import uuid
import tempfile

from .usuarios import authentication_backend, current_user, fastapi_users



@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(fastapi_users.get_auth_router(authentication_backend), prefix="/auth/jwt", tags=["auth"])

app.include_router(
    fastapi_users.get_register_router(LeerUsuario, CrearUsuario),
    prefix="/auth/register",
    tags=["auth"],
)

app.include_router(fastapi_users.get_reset_password_router(), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_verify_router(LeerUsuario), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_users_router(LeerUsuario, ActualizarUsuario), prefix="/users", tags=["users"])


@app.post("/upload")
async def upload_file(
    pieFoto: str = Form(...),
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_async_session)
):
    path_archivo_temporal = None
    try:
        # Guardar el archivo temporalmente
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            path_archivo_temporal = temp_file.name
        
        # 2. Subir a ImageKit (Sintaxis adaptada a imagekitio v5)
        with open(path_archivo_temporal, "rb") as archivo_a_subir:
            upload_result = imagekit.files.upload(
                file=archivo_a_subir,
                file_name=file.filename,
                use_unique_file_name=True,
                tags=["backend-upload"]
            )

        if upload_result and upload_result.url:

            # Crear un nuevo posteo en la base de datos
            posteo = Posteo(
                pieFoto=pieFoto,
                url=upload_result.url,  # Aquí deberías generar o almacenar la URL real del archivo subido
                tipo_archivo="video" if file.content_type.startswith("video/") else "foto",  # Aquí deberías determinar el tipo de archivo real
                nombre_archivo=upload_result.name  # Aquí deberías obtener el nombre real del archivo subido
            )
            session.add(posteo)
            await session.commit()
            await session.refresh(posteo)
            return posteo
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al subir el archivo: {str(e)}")
    finally:
        if path_archivo_temporal and os.path.exists(path_archivo_temporal):
            os.unlink(path_archivo_temporal)
        file.file.close()  # Cerrar el archivo subido    


@app.get("/feed")
async def get_feed(session: AsyncSession = Depends(get_async_session)):
    resultado = await session.execute(select(Posteo).order_by(Posteo.creado_en.desc()))
    posteos = [row[0] for row in resultado.all()]

    data_posteos = []
    for posteo in posteos:
        data_posteos.append(
            {
                "id": str(posteo.id),
                "pieFoto": posteo.pieFoto,
                "url": posteo.url,  
                "tipo_archivo": posteo.tipo_archivo,
                "nombre_archivo": posteo.nombre_archivo,
                "creado_en": posteo.creado_en.isoformat()  # Convertir a string en formato ISO
            }
        )

    return {"posteos": data_posteos}

@app.delete("/posteo/{posteo_id}")
async def eliminar_posteo(posteo_id: str, session: AsyncSession = Depends(get_async_session)):
    try:
        posteo_uuid = uuid.UUID(posteo_id)
        resultado = await session.execute(select(Posteo).where(Posteo.id == posteo_uuid))
        posteo = resultado.scalar_one_or_none()
        if not posteo:
            raise HTTPException(status_code=404, detail="Posteo no encontrado")
        await session.delete(posteo)
        await session.commit()

        return {"message": "Posteo eliminado exitosamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el posteo: {str(e)}")