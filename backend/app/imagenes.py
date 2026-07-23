import os
from dotenv import load_dotenv
from imagekitio import ImageKit

load_dotenv()

# En las versiones actuales de imagekitio se usa 'public_key' en camelCase o 'public_key' pasando la configuración.
# Si tu versión requiere positional u otro nombre, esta es la forma compatible:
imagekit = ImageKit(
    
)
