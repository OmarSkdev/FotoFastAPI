from fastapi import FastAPI, Form, HTTPException, File, UploadFile, Depends
from sqlalchemy import select
from schemas import CrearPosteo, RespuestaPosteo
from db import Posteo, get_async_session, create_db_and_tables
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/upload")
async def upload_file(
    pieFoto: str = Form(...),
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_async_session)
):
    posteo = Posteo(
        pieFoto=pieFoto,
        url="dummy_url",  # Aquí deberías generar o almacenar la URL real del archivo subido
        tipo_archivo="foto",  # Aquí deberías determinar el tipo de archivo real
        nombre_archivo="dummy_name"  # Aquí deberías obtener el nombre real del archivo subido
    )
    session.add(posteo)
    await session.commit()
    await session.refresh(posteo)
    return posteo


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