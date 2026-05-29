<?php

header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET, POST");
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
        listarUsuarios($conn);
        break;

    case "POST":
        crearUsuario($conn);
        break;

    default:
        echo json_encode([
            "success" => false,
            "mensaje" => "Método no permitido"
        ]);
        break;
}

function listarUsuarios($conn) {
    try {
        $sql = "SELECT id_usuario, nombre, email, rol 
                FROM usuarios 
                ORDER BY id_usuario DESC";

        $stmt = $conn->prepare($sql);
        $stmt->execute();

        $usuarios = $stmt->fetchAll(PDO::FETCH_ASSOC);

        echo json_encode([
            "success" => true,
            "usuarios" => $usuarios
        ]);

    } catch (PDOException $e) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Error al listar usuarios: " . $e->getMessage()
        ]);
    }
}

function crearUsuario($conn) {
    $data = json_decode(file_get_contents("php://input"), true);

    if (
        !isset($data["nombre"]) ||
        !isset($data["email"]) ||
        !isset($data["password"])
    ) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Faltan datos: nombre, email y password son obligatorios"
        ]);
        exit;
    }

    $nombre = $data["nombre"];
    $email = $data["email"];
    $password = password_hash($data["password"], PASSWORD_DEFAULT);
    $rol = isset($data["rol"]) ? $data["rol"] : "usuario";

    if ($rol != "bibliotecario" && $rol != "usuario") {
        echo json_encode([
            "success" => false,
            "mensaje" => "Rol no válido. Debe ser bibliotecario o usuario"
        ]);
        exit;
    }

    try {
        // Comprobar si el email ya existe
        $sqlCheck = "SELECT id_usuario FROM usuarios WHERE email = :email LIMIT 1";
        $stmtCheck = $conn->prepare($sqlCheck);
        $stmtCheck->bindParam(":email", $email);
        $stmtCheck->execute();

        if ($stmtCheck->rowCount() > 0) {
            echo json_encode([
                "success" => false,
                "mensaje" => "Ya existe un usuario con ese email"
            ]);
            exit;
        }

        // De momento guardamos la contraseña en texto plano
        // Más adelante podemos mejorarlo con password_hash
        $sql = "INSERT INTO usuarios (nombre, email, password, rol)
                VALUES (:nombre, :email, :password, :rol)";

        $stmt = $conn->prepare($sql);
        $stmt->bindParam(":nombre", $nombre);
        $stmt->bindParam(":email", $email);
        $stmt->bindParam(":password", $password);
        $stmt->bindParam(":rol", $rol);

        $stmt->execute();

        echo json_encode([
            "success" => true,
            "mensaje" => "Usuario creado correctamente",
            "id_usuario" => $conn->lastInsertId()
        ]);

    } catch (PDOException $e) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Error al crear usuario: " . $e->getMessage()
        ]);
    }
}