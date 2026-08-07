# app.py — API REST completa con Flask + MongoDB + Auditoría

from flask import Flask, jsonify, request, render_template
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
from dotenv import load_dotenv
import os

# ── Configuración ─────────────────────────────────

app = Flask(__name__)

# Cargar variables del archivo .env
load_dotenv()

# Obtener URI desde .env
URI = os.environ.get("MONGO_URI")

# Conexión autenticada a MongoDB
client = MongoClient(URI)

print("USANDO CONEXIÓN AUTENTICADA")

db = client["tienda_db"]

# Colecciones
col = db["productos"]
col_auditoria = db["auditoria"]

# ── Funciones auxiliares ──────────────────────────

def formato(doc):
    doc["_id"] = str(doc["_id"])
    return doc

def registrar_auditoria(accion, documento):
    col_auditoria.insert_one({
        "usuario": "tienda_app",
        "accion": accion,
        "fecha": datetime.utcnow(),
        "ip": request.remote_addr,
        "resumen": str(documento)
    })

# ── Página principal ──────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

# ── GET /api/productos — todos ────────────────────

@app.route("/api/productos", methods=["GET"])
def get_todos():
    docs = list(col.find())
    return jsonify([formato(d) for d in docs])

# ── GET /api/productos/<id> — uno por id ──────────

@app.route("/api/productos/<id>", methods=["GET"])
def get_uno(id):

    try:
        doc = col.find_one({"_id": ObjectId(id)})

        if doc:
            return jsonify(formato(doc))

        return jsonify({"error": "No encontrado"}), 404

    except:
        return jsonify({"error": "ID inválido"}), 400

# ── POST /api/productos — crear ───────────────────

@app.route("/api/productos", methods=["POST"])
def crear():

    datos = request.json

    # Validación básica
    if not datos.get("precio") or datos["precio"] <= 0:
        return jsonify({"error": "Precio inválido"}), 400

    # Fecha de creación
    datos["creado_en"] = datetime.utcnow()

    resultado = col.insert_one(datos)

    # Registrar auditoría
    registrar_auditoria("INSERT", datos)

    return jsonify({
        "id": str(resultado.inserted_id)
    }), 201

# ── PUT /api/productos/<id> — actualizar ──────────

@app.route("/api/productos/<id>", methods=["PUT"])
def actualizar(id):

    try:
        datos = request.json

        col.update_one(
            {"_id": ObjectId(id)},
            {"$set": datos}
        )

        return jsonify({
            "mensaje": "Actualizado"
        })

    except:
        return jsonify({"error": "ID inválido"}), 400

# ── DELETE /api/productos/<id> — eliminar ─────────

@app.route("/api/productos/<id>", methods=["DELETE"])
def eliminar(id):

    try:
        doc = col.find_one({"_id": ObjectId(id)})

        if not doc:
            return jsonify({"error": "No encontrado"}), 404

        col.delete_one({"_id": ObjectId(id)})

        # Registrar auditoría
        registrar_auditoria("DELETE", doc)

        return jsonify({
            "mensaje": "Eliminado"
        })

    except:
        return jsonify({"error": "ID inválido"}), 400

# ── GET /api/productos/categoria/<nombre> ─────────

@app.route("/api/productos/categoria/<nombre>", methods=["GET"])
def get_por_categoria(nombre):

    docs = list(col.find({
        "categoria": nombre
    }))

    return jsonify([formato(d) for d in docs])

# ── AUDITORÍA REAL (INSERT y DELETE) ──────────────

@app.route("/api/auditoria", methods=["GET"])
def auditoria():

    docs = list(col_auditoria.find().sort("fecha", -1))

    return jsonify([formato(d) for d in docs])

# ── Arrancar el servidor ──────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5000)