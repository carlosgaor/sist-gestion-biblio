<?php

header("Content-Type: application/json");

require_once "config/database.php";

$database = new Database();
$conn = $database->getConnection();

if ($conn) {
    echo json_encode([
        "success" => true,
        "mensaje" => "Conexión correcta"
    ]);
} else {
    echo json_encode([
        "success" => false,
        "mensaje" => "No se pudo conectar"
    ]);
}