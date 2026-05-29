import requests

BASE_URL = "http://localhost/biblioteca/backend_php/api"


def login(email, password):
    try:
        response = requests.post(
            f"{BASE_URL}/login.php",
            json={
                "email": email,
                "password": password
            },
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo conectar con el servidor"
        }


def obtener_libros():
    try:
        response = requests.get(
            f"{BASE_URL}/libros.php",
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo obtener la lista de libros"
        }


def obtener_usuarios():
    try:
        response = requests.get(
            f"{BASE_URL}/usuarios.php",
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo obtener la lista de usuarios"
        }


def obtener_prestamos():
    try:
        response = requests.get(
            f"{BASE_URL}/prestamos.php",
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo obtener la lista de préstamos"
        }


def registrar_prestamo(id_usuario, id_libro):
    try:
        response = requests.post(
            f"{BASE_URL}/prestamos.php",
            json={
                "id_usuario": id_usuario,
                "id_libro": id_libro
            },
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo registrar el préstamo"
        }


def registrar_devolucion(id_prestamo):
    try:
        response = requests.put(
            f"{BASE_URL}/prestamos.php",
            json={
                "id_prestamo": id_prestamo
            },
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo registrar la devolución"
        }

def crear_libro(titulo, autor, anio, disponible=1):
    try:
        response = requests.post(
            f"{BASE_URL}/libros.php",
            json={
                "titulo": titulo,
                "autor": autor,
                "anio": anio,
                "disponible": disponible
            },
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo crear el libro"
        }


def editar_libro(id_libro, titulo, autor, anio, disponible):
    try:
        response = requests.put(
            f"{BASE_URL}/libros.php",
            json={
                "id_libro": id_libro,
                "titulo": titulo,
                "autor": autor,
                "anio": anio,
                "disponible": disponible
            },
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo editar el libro"
        }


def eliminar_libro(id_libro):
    try:
        response = requests.delete(
            f"{BASE_URL}/libros.php",
            json={
                "id_libro": id_libro
            },
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo eliminar el libro"
        }                
        
def crear_usuario(nombre, email, password, rol):
    try:
        response = requests.post(
            f"{BASE_URL}/usuarios.php",
            json={
                "nombre": nombre,
                "email": email,
                "password": password,
                "rol": rol
            },
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo crear el usuario"
        }
        
def obtener_libro_por_id(id_libro):
    try:
        response = requests.get(
            f"{BASE_URL}/libros.php",
            params={
                "id_libro": id_libro
            },
            timeout=5
        )
        return response.json()
    except requests.exceptions.RequestException:
        return {
            "success": False,
            "mensaje": "No se pudo obtener la información del libro"
        }