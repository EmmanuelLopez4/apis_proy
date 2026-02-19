from flask import Flask, request, jsonify
import sqlite3
import os
import pickle
from utils.face_utils import guardar_rostro, obtener_encoding, comparar_rostros, validar_liveness

app = Flask(__name__)
DB = "database.db"

def init_db():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Usuario (
        id_usuario INTEGER PRIMARY KEY,
        nom_usuario TEXT,
        estatus TEXT
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Biometria (
        id_bio INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario1 INTEGER,
        encoding BLOB,
        FOREIGN KEY (id_usuario1) REFERENCES Usuario (id_usuario)
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Acceso (
        id_access INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario_acceso INTEGER,
        fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        tipo TEXT,
        FOREIGN KEY (id_usuario_acceso) REFERENCES Usuario (id_usuario)
    )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/registrar", methods=["POST"])
def registrar_alumno():
    id_usuario = request.form["id_usuario"]
    nombre = request.form["nombre"]
    archivo = request.files["foto"]

    ruta = guardar_rostro(nombre, archivo)
    encoding = obtener_encoding(ruta)

    if encoding is None:
        return jsonify({"error": "No se detectó rostro"}), 400

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Usuario (id_usuario, nom_usuario, estatus) VALUES (?, ?, ?)",
        (id_usuario, nombre, 'Activo')
    )
    cursor.execute(
        "INSERT INTO Biometria (id_usuario1, encoding) VALUES (?, ?)",
        (id_usuario, pickle.dumps(encoding))
    )
    conn.commit()
    conn.close()

    return jsonify({"mensaje": "Usuario registrado correctamente"})

@app.route("/verificar", methods=["POST"])
def verificar_acceso():
    if 'foto' not in request.files:
        return jsonify({"error": "No se envió foto"}), 400

    archivo = request.files["foto"]
    ruta_temp = "temp.jpg"
    archivo.save(ruta_temp)

    if not validar_liveness(ruta_temp):
        os.remove(ruta_temp)
        return jsonify({"mensaje": "Fraude detectado"}), 403

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute("SELECT id_usuario1, encoding FROM Biometria")
    registros = cursor.fetchall()

    for reg in registros:
        user_id, encoding_blob = reg
        encoding_guardado = pickle.loads(encoding_blob)

        if comparar_rostros(encoding_guardado, ruta_temp):
            cursor.execute(
                "INSERT INTO Acceso (id_usuario_acceso, tipo) VALUES (?, ?)",
                (user_id, 'Autorizado')
            )
            conn.commit()
            conn.close()
            os.remove(ruta_temp)
            return jsonify({"mensaje": "Acceso permitido", "usuario_id": user_id})

    conn.close()
    os.remove(ruta_temp)
    return jsonify({"mensaje": "Acceso denegado"}), 403

@app.route("/accesos", methods=["GET"])
def ver_accesos():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT Usuario.nom_usuario, Acceso.fecha
    FROM Acceso
    JOIN Usuario ON Usuario.id_usuario = Acceso.id_usuario_acceso
    ORDER BY Acceso.fecha DESC
    """)
    registros = cursor.fetchall()
    conn.close()

    lista = [{"nombre": r[0], "fecha": r[1]} for r in registros]
    return jsonify(lista)

if __name__ == "__main__":
    app.run(debug=True)