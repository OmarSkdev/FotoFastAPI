from fastapi import FastAPI, HTTPException
from schemas import CrearPosteo

app = FastAPI()

texto_posteos = {
    1: {"titulo": "Nuevo Posteo", "contenido": "Este es el contenido del posteo."},
    2: {"titulo": "Guía de Productividad", "contenido": "Descubre cómo organizar tu día en bloques de tiempo de 25 minutos."},
    3: {"titulo": "Novedades Tecnológicas", "contenido": "Analizamos los últimos avances en inteligencia artificial de esta semana."},
    4: {"titulo": "Receta Saludable", "contenido": "Prepara un almuerzo nutritivo en menos de 15 minutos con estos pasos."},
    5: {"titulo": "Rutina de Ejercicios", "contenido": "Cinco ejercicios clave para fortalecer el torso sin salir de casa."},
    6: {"titulo": "Recomendación de Lectura", "contenido": "Este libro cambiará tu perspectiva sobre las finanzas personales."},
    7: {"titulo": "Consejo de Programación", "contenido": "Optimiza tu código utilizando funciones lambda y comprensión de listas."},
    8: {"titulo": "Tendencias de Diseño", "contenido": "El minimalismo y los tonos tierra dominan las interfaces este año."},
    9: {"titulo": "Destino Turístico", "contenido": "Explora los rincones ocultos y menos transitados de la Patagonia."},
    10: {"titulo": "Salud Mental", "contenido": "Tres técnicas sencillas de respiración para reducir el estrés diario."},
    11: {"titulo": "Finanzas Claras", "contenido": "Aprende la regla del 50/30/20 para administrar mejor tus ingresos."}
}

@app.get("/posteos")
def obtener_posteos(limite: int = None):
    if limite:
        return list(texto_posteos.values())[:limite]
    return texto_posteos

@app.get("/posteos/{id}")
def obtener_posteo(id: int):
    if id not in texto_posteos:
        raise HTTPException(status_code=404, detail="Posteo no encontrado")
    return texto_posteos.get(id)

@app.post("/posteos")
def crear_posteo(posteo: CrearPosteo):
    nuevo_posteo = {"titulo": posteo.titulo, "contenido": posteo.contenido}
    texto_posteos[max(texto_posteos.keys()) + 1] = nuevo_posteo
    return nuevo_posteo