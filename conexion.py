# conexion.py

import os
from dotenv import load_dotenv
from pymongo import MongoClient

# Cargar variables del archivo .env
load_dotenv()

URI = os.environ.get("MONGO_URI")

# Crear conexión
client = MongoClient(URI)

# Base de datos
db = client["tienda_db"]

# Colecciones
col_productos = db["productos"]
col_auditoria = db["auditoria"]

print("Conexión a MongoDB exitosa")
print("BD conectada:", db.name)