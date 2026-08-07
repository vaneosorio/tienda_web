# app.py — archivo principal del servidor

# Importar Flask
from flask import Flask, jsonify
from conexion import col_productos
from bson import ObjectId

# Crear la aplicación Flask
# __name__ le dice a Flask dónde está el archivo
app = Flask(__name__)

# Función auxiliar para convertir _id a string
# (MongoDB usa ObjectId, JSON necesita string)
def doc_a_dict(doc):
    doc["_id"] = str(doc["_id"])  # convertir ObjectId a string
    return doc

# Ruta para insertar un producto
@app.route("/insertar")
def insertar():

    # Crear el documento como diccionario
    producto = {
        "nombre": "Teclado Mecánico",
        "precio": 185000,
        "categoria": "periféricos",
        "stock": 24,
        "activo": True
    }

    # Insertar en MongoDB
    resultado = col_productos.insert_one(producto)

    # insert_one() devuelve el _id generado
    return f"Producto insertado con id: {resultado.inserted_id}"

# Lista de diccionarios = lista de documentos
productos = [
    {"nombre": "Mouse Gamer", "precio": 95000, "activo": True},
    {"nombre": "Monitor 27'", "precio": 850000, "activo": True},
    {"nombre": "Webcam HD", "precio": 210000, "activo": False},
    {"nombre": "SSD 1TB", "precio": 320000, "activo": True},
    {"nombre": "Auriculares BT", "precio": 280000, "activo": True},
]

# Ruta para insertar varios productos
@app.route("/cargar-datos")
def cargar_datos():
    resultado = col_productos.insert_many(productos)
    return f"Insertados: {len(resultado.inserted_ids)} documentos"

@app.route("/api/productos")
def get_productos():
    productos = list(col_productos.find())
    productos = [doc_a_dict(p) for p in productos]
    return jsonify(productos)

@app.route("/api/activos")
def get_activos():
    docs = list(col_productos.find({"activo": True}))
    docs = [doc_a_dict(d) for d in docs]
    return jsonify(docs)


@app.route("/api/productos/caros")
def get_caros():

    docs = list(col_productos.find({
        "precio": {
            "$gt": 200000
        }
    }))

    docs = [doc_a_dict(d) for d in docs]

    return jsonify(docs)

@app.route("/actualizar")
def actualizar():

    col_productos.update_one(
        {"nombre": "Teclado Mecánico"},
        {"$set": {"precio": 195000}}
    )

    return "Producto actualizado correctamente"


# Una 'ruta' es una URL que el servidor responde
@app.route("/")
def inicio():
    return "¡Hola! El servidor Flask está funcionando"

@app.route("/info")
def info():
    return "Taller Python + MongoDB - vanessa"

# Otra ruta
@app.route("/saludo")
def saludo():
    return "Bienvenido al taller de Python + MongoDB"

# Arrancar el servidor
if __name__ == "__main__":
    app.run(debug=True, port=5000)