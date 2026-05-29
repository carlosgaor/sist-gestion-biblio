<?php

header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET, POST, PUT, DELETE");
header("Access-Control-Allow-Headers: Content-Type");

require_once "../config/database.php";

$database = new Database();
$conn = $database->getConnection();

if (!$conn) {
    echo json_encode([
        "success" => false,
        "mensaje" => "No se pudo conectar con bd"
    ]);
    exit;
}

$method = $_SERVER["REQUEST_METHOD"];

switch ($method) {
    case "GET":
    if (isset($_GET["id_libro"])) {
        obtenerLibroPorId($conn, $_GET["id_libro"]);
    } else {
        listarLibros($conn);
    }
    break;

    case "POST":
        crearLibro($conn);
        break;

    case "PUT":
        editarLibro($conn);
        break;

    case "DELETE":
        eliminarLibro($conn);
        break;

    default:
        echo json_encode([
            "success" => false,
            "mensaje" => "Método no permitido"
        ]);
        break;
}

function listarLibros($conn) {
    try {
        $sql = "SELECT id_libro, titulo, autor, anio, disponible FROM libros ORDER BY id_libro DESC";
        $stmt = $conn->prepare($sql);
        $stmt->execute();

        $libros = $stmt->fetchAll(PDO::FETCH_ASSOC);

        echo json_encode([
            "success" => true,
            "libros" => $libros
        ]);

    } catch (PDOException $e) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Erro listar libros: " . $e->getMessage()
        ]);
    }
}

function obtenerLibroPorId($conn, $id_libro) {
    try {
        $sql = "SELECT id_libro, titulo, autor, anio, disponible 
                FROM libros 
                WHERE id_libro = :id_libro
                LIMIT 1";

        $stmt = $conn->prepare($sql);
        $stmt->bindParam(":id_libro", $id_libro);
        $stmt->execute();

        if ($stmt->rowCount() == 0) {
            echo json_encode([
                "success" => false,
                "mensaje" => "Libro no encontrado"
            ]);
            return;
        }

        $libro = $stmt->fetch(PDO::FETCH_ASSOC);

        echo json_encode([
            "success" => true,
            "libro" => $libro
        ]);

    } catch (PDOException $e) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Error obtener libro: " . $e->getMessage()
        ]);
    }
}


function crearLibro($conn) {
    $data = json_decode(file_get_contents("php://input"), true);

    if (
        !isset($data["titulo"]) ||
        !isset($data["autor"]) ||
        !isset($data["anio"])
    ) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Faltan datos "
        ]);
        exit;
    }

    $titulo = $data["titulo"];
    $autor = $data["autor"];
    $anio = $data["anio"];
    $disponible = isset($data["disponible"]) ? $data["disponible"] : 1;

    try {
        $sql = "INSERT INTO libros (titulo, autor, anio, disponible)
                VALUES (:titulo, :autor, :anio, :disponible)";

        $stmt = $conn->prepare($sql);
        $stmt->bindParam(":titulo", $titulo);
        $stmt->bindParam(":autor", $autor);
        $stmt->bindParam(":anio", $anio);
        $stmt->bindParam(":disponible", $disponible);

        $stmt->execute();

        echo json_encode([
            "success" => true,
            "mensaje" => "Libro añadido correctamente",
            "id_libro" => $conn->lastInsertId()
        ]);

    } catch (PDOException $e) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Error al crear libro: " . $e->getMessage()
        ]);
    }
}

function editarLibro($conn) {
    $data = json_decode(file_get_contents("php://input"), true);

    if (
        !isset($data["id_libro"]) ||
        !isset($data["titulo"]) ||
        !isset($data["autor"]) ||
        !isset($data["anio"]) ||
        !isset($data["disponible"])
    ) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Faltan datos: id_libro, titulo, autor, anio y disponible son obligatorios"
        ]);
        exit;
    }

    $id_libro = $data["id_libro"];
    $titulo = $data["titulo"];
    $autor = $data["autor"];
    $anio = $data["anio"];
    $disponible = $data["disponible"];

    try {
        $sql = "UPDATE libros
                SET titulo = :titulo,
                    autor = :autor,
                    anio = :anio,
                    disponible = :disponible
                WHERE id_libro = :id_libro";

        $stmt = $conn->prepare($sql);
        $stmt->bindParam(":titulo", $titulo);
        $stmt->bindParam(":autor", $autor);
        $stmt->bindParam(":anio", $anio);
        $stmt->bindParam(":disponible", $disponible);
        $stmt->bindParam(":id_libro", $id_libro);

        $stmt->execute();

        if ($stmt->rowCount() > 0) {
            echo json_encode([
                "success" => true,
                "mensaje" => "Libro actualizado correctamente"
            ]);
        } else {
            echo json_encode([
                "success" => false,
                "mensaje" => "No se encontró el libro "
            ]);
        }

    } catch (PDOException $e) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Error al editar libro: " . $e->getMessage()
        ]);
    }
}

function eliminarLibro($conn) {
    $data = json_decode(file_get_contents("php://input"), true);

    if (!isset($data["id_libro"])) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Falta el id_libro"
        ]);
        exit;
    }

    $id_libro = $data["id_libro"];

    try {
        $sql = "DELETE FROM libros WHERE id_libro = :id_libro";

        $stmt = $conn->prepare($sql);
        $stmt->bindParam(":id_libro", $id_libro);

        $stmt->execute();

        if ($stmt->rowCount() > 0) {
            echo json_encode([
                "success" => true,
                "mensaje" => "Libro eliminado correctamente"
            ]);
        } else {
            echo json_encode([
                "success" => false,
                "mensaje" => "No se encontró el libro"
            ]);
        }

    } catch (PDOException $e) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Error al eliminar libro: " . $e->getMessage()
        ]);
    }
}