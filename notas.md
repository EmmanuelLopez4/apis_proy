# Sistema de Control de Acceso Biométrico - Proyecto Integradora

Este proyecto consiste en un sistema de control de acceso mediante reconocimiento facial, desarrollado para la materia de Integradora bajo la metodología **Scrum**. El sistema utiliza una API REST para gestionar el registro y la verificación de usuarios, integrando una capa de seguridad de detección de vida pasiva (Passive Liveness Detection).

## Características principales
* **Reconocimiento Facial**: Utiliza la librería `face_recognition` para identificar usuarios registrados.
* **Detección de Vida Pasiva**: Implementa un algoritmo basado en la varianza del Laplaciano para prevenir fraudes con fotografías o pantallas.
* **Persistencia de Datos**: Gestión de usuarios y registros de acceso mediante **SQLite**.
* **API REST**: Desarrollada con **Flask** para facilitar la integración con otros servicios o interfaces.

## Estructura del Proyecto
* `app.py`: Servidor Flask con los servicios de registro, verificación y consulta de accesos.
* `utils/face_utils.py`: Funciones de procesamiento de imagen, encodings y validación de liveness.
* `database.db`: Base de datos relacional con las tablas `Usuario`, `Biometria` y `Acceso`.

## Requisitos
Para instalar las dependencias necesarias, ejecuta:
```bash
pip install -r requirements.txt