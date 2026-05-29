<?php

header("Content-Type: application/json");
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: POST");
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

// Recibir datos JSON
$data = json_decode(file_get_contents("php://input"), true);

// Validar que lleguen los datos
if (!isset($data["email"]) || !isset($data["password"])) {
    echo json_encode([
        "success" => false,
        "mensaje" => "Faltan datos: email y password son obligatorios"
    ]);
    exit;
}

$email = $data["email"];
$password = $data["password"];

try {
    $sql = "SELECT id_usuario, nombre, email, password, rol 
            FROM usuarios 
            WHERE email = :email 
            LIMIT 1";

    $stmt = $conn->prepare($sql);
    $stmt->bindParam(":email", $email);
    $stmt->execute();

    if ($stmt->rowCount() == 0) {
        echo json_encode([
            "success" => false,
            "mensaje" => "Usuario no encontrado"
        ]);
        exit;
    }

    $usuario = $stmt->fetch(PDO::FETCH_ASSOC);

    $passwordCorrecta = false;

// Comprueba contraseñas cifradas con password_hash
if (password_verify($password, $usuario["password"])) {
    $passwordCorrecta = true;
}

// Compatibilidad temporal con usuarios antiguos guardados en texto plano
if ($password == $usuario["password"]) {
    $passwordCorrecta = true;
}

if (!$passwordCorrecta) {
    echo json_encode([
        "success" => false,
        "mensaje" => "Contraseña incorrecta"
    ]);
    exit;
}


    echo json_encode([
        "success" => true,
        "mensaje" => "Login correcto",
        "usuario" => [
            "id_usuario" => $usuario["id_usuario"],
            "nombre" => $usuario["nombre"],
            "email" => $usuario["email"],
            "rol" => $usuario["rol"]
        ]
    ]);

} catch (PDOException $e) {
    echo json_encode([
        "success" => false,
        "mensaje" => "Error en el login: " . $e->getMessage()
    ]);
}