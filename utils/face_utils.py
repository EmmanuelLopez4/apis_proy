import face_recognition
import numpy as np
import cv2
import os

# Carpeta para almacenar las imágenes de los rostros registrados
RUTA_ROSTROS = "static/rostros"

# Crear la carpeta si no existe
if not os.path.exists(RUTA_ROSTROS):
    os.makedirs(RUTA_ROSTROS)

def guardar_rostro(nombre, archivo):
    ruta = os.path.join(RUTA_ROSTROS, f"{nombre}.jpg")
    archivo.save(ruta)
    return ruta

def obtener_encoding(imagen_path):
    imagen = face_recognition.load_image_file(imagen_path)
    encodings = face_recognition.face_encodings(imagen)
    if len(encodings) > 0:
        return encodings[0]
    return None

def comparar_rostros(encoding_registrado, imagen_nueva):
    imagen = face_recognition.load_image_file(imagen_nueva)
    encodings = face_recognition.face_encodings(imagen)
    if len(encodings) == 0:
        return False
    # Compara el encoding guardado en la base de datos con el nuevo rostro detectado
    resultado = face_recognition.compare_faces([encoding_registrado], encodings[0])
    return resultado[0]

def validar_liveness(imagen_path):
    img = cv2.imread(imagen_path)
    if img is None:
        return False
    
    # Algoritmo de Laplaciano para medir nitidez y textura (Passive Liveness Detection)
    # Las fotos o pantallas suelen tener una textura más plana o borrosa
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    
    # Umbral de seguridad (ajustable según la calidad de tu cámara)
    if laplacian_var < 100:
        return False
        
    return True