<?php

header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET, POST, PUT");
header("Access-Control-Allow-Headers: Content-Type");

require_once "../config/database.php";

$database = new Database();
$conn = $database->getConnection();

if (!$conn) {
    echo json_encode([
        "success" => false,
        "mensaje" => "No se pudo conectar con la base de datos"
    ]);
    exit;
}

$method = $_SERVER["REQUEST_METHOD"];

switch ($method) {
    case "GET":
        listarPrestamosActivos($conn);
        break;

    case "POST":
        registrarPrestamo($conn);
        break;

    case "PUT":
        registrarDevolucion($conn);
        break;

    default:
        echo json_encode([
            "success" => false,
            "mensaje" => "Método no permitido"
        ]);
        break;
}

function listarPrestamosActivos($conn) {
    try {
        $sql = "SELECT 
                    p.id_prestamo,
                    p.id_usuario,
                    u.nombre AS nombre_usuario,
                    u.email,
                    p.id_libro,
                    l.titulo AS titulo_libro,
                    l.autor,
                    p.fecha_prestamo,
                    p.fecha_devolucion,
                    p.activo
                FROM prestamos p
                INNER JOIN usuarios u ON p.id_usuario = u.id_usuario
                INNER JOIN libros l ON p.id_libro = l.id_libro
                WHERE p.activo = 1
                ORDER BY p.id_prestamo DESC";

        $stmt = $conn->prepare($sql);
        $stmt->execute();

        $prestamos = $stmt->fetchAll(PDO::FETCH_ASSOC);

        echo json_encode([
            "success" => true,
            "prestamos" => $prestamos
        ]);

    } catch (PDOException $e) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Error al listar préstamos: " . $e->getMessage()
        ]);
    }
}

function registrarPrestamo($conn) {
    $data = json_decode(file_get_contents("php://input"), true);

    if (
        !isset($data["id_usuario"]) ||
        !isset($data["id_libro"])
    ) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Faltan datos: id_usuario e id_libro son obligatorios"
        ]);
        exit;
    }

    $id_usuario = $data["id_usuario"];
    $id_libro = $data["id_libro"];

    try {
        // 1. Comprobar que el usuario existe
        $sqlUsuario = "SELECT id_usuario FROM usuarios WHERE id_usuario = :id_usuario LIMIT 1";
        $stmtUsuario = $conn->prepare($sqlUsuario);
        $stmtUsuario->bindParam(":id_usuario", $id_usuario);
        $stmtUsuario->execute();

        if ($stmtUsuario->rowCount() == 0) {
            echo json_encode([
                "success" => false,
                "mensaje" => "El usuario no existe"
            ]);
            exit;
        }

        // 2. Comprobar que el libro existe y está disponible
        $sqlLibro = "SELECT id_libro, disponible FROM libros WHERE id_libro = :id_libro LIMIT 1";
        $stmtLibro = $conn->prepare($sqlLibro);
        $stmtLibro->bindParam(":id_libro", $id_libro);
        $stmtLibro->execute();

        if ($stmtLibro->rowCount() == 0) {
            echo json_encode([
                "success" => false,
                "mensaje" => "El libro no existe"
            ]);
            exit;
        }

        $libro = $stmtLibro->fetch(PDO::FETCH_ASSOC);

        if ($libro["disponible"] != 1) {
            echo json_encode([
                "success" => false,
                "mensaje" => "El libro no está disponible"
            ]);
            exit;
        }

        // 3. Crear préstamo y actualizar libro dentro de una transacción
        $conn->beginTransaction();

        $sqlPrestamo = "INSERT INTO prestamos (id_usuario, id_libro, fecha_prestamo, fecha_devolucion, activo)
                        VALUES (:id_usuario, :id_libro, CURDATE(), NULL, 1)";

        $stmtPrestamo = $conn->prepare($sqlPrestamo);
        $stmtPrestamo->bindParam(":id_usuario", $id_usuario);
        $stmtPrestamo->bindParam(":id_libro", $id_libro);
        $stmtPrestamo->execute();

        $id_prestamo = $conn->lastInsertId();

        $sqlActualizarLibro = "UPDATE libros SET disponible = 0 WHERE id_libro = :id_libro";
        $stmtActualizarLibro = $conn->prepare($sqlActualizarLibro);
        $stmtActualizarLibro->bindParam(":id_libro", $id_libro);
        $stmtActualizarLibro->execute();

        $conn->commit();

        echo json_encode([
            "success" => true,
            "mensaje" => "Préstamo registrado correctamente",
            "id_prestamo" => $id_prestamo
        ]);

    } catch (PDOException $e) {
        if ($conn->inTransaction()) {
            $conn->rollBack();
        }

        echo json_encode([
            "success" => false,
            "mensaje" => "Error al registrar préstamo: " . $e->getMessage()
        ]);
    }
}

function registrarDevolucion($conn) {
    $data = json_decode(file_get_contents("php://input"), true);

    if (!isset($data["id_prestamo"])) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Falta el id_prestamo"
        ]);
        exit;
    }

    $id_prestamo = $data["id_prestamo"];

    try {
        // 1. Buscar préstamo activo
        $sqlPrestamo = "SELECT id_prestamo, id_libro, activo
                        FROM prestamos
                        WHERE id_prestamo = :id_prestamo
                        LIMIT 1";

        $stmtPrestamo = $conn->prepare($sqlPrestamo);
        $stmtPrestamo->bindParam(":id_prestamo", $id_prestamo);
        $stmtPrestamo->execute();

        if ($stmtPrestamo->rowCount() == 0) {
            echo json_encode([
                "success" => false,
                "mensaje" => "El préstamo no existe"
            ]);
            exit;
        }

        $prestamo = $stmtPrestamo->fetch(PDO::FETCH_ASSOC);

        if ($prestamo["activo"] != 1) {
            echo json_encode([
                "success" => false,
                "mensaje" => "El préstamo ya fue devuelto"
            ]);
            exit;
        }

        $id_libro = $prestamo["id_libro"];

        // 2. Registrar devolución y actualizar disponibilidad dentro de una transacción
        $conn->beginTransaction();

        $sqlDevolucion = "UPDATE prestamos
                          SET fecha_devolucion = CURDATE(),
                              activo = 0
                          WHERE id_prestamo = :id_prestamo";

        $stmtDevolucion = $conn->prepare($sqlDevolucion);
        $stmtDevolucion->bindParam(":id_prestamo", $id_prestamo);
        $stmtDevolucion->execute();

        $sqlLibro = "UPDATE libros SET disponible = 1 WHERE id_libro = :id_libro";
        $stmtLibro = $conn->prepare($sqlLibro);
        $stmtLibro->bindParam(":id_libro", $id_libro);
        $stmtLibro->execute();

        $conn->commit();

        echo json_encode([
            "success" => true,
            "mensaje" => "Devolución registrada correctamente"
        ]);

    } catch (PDOException $e) {
        if ($conn->inTransaction()) {
            $conn->rollBack();
        }

        echo json_encode([
            "success" => false,
            "mensaje" => "Error al registrar devolución: " . $e->getMessage()
        ]);
    }
}