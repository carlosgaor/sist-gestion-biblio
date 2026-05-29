<?php

require_once "../config/database.php";

if (!isset($_GET["id_libro"])) {
    echo "Falta el id_libro";
    exit;
}

$id_libro = $_GET["id_libro"];

$database = new Database();
$conn = $database->getConnection();

if (!$conn) {
    echo "No se pudo conectar con la base de datos";
    exit;
}

try {
    $sql = "SELECT id_libro, titulo 
            FROM libros 
            WHERE id_libro = :id_libro 
            LIMIT 1";

    $stmt = $conn->prepare($sql);
    $stmt->bindParam(":id_libro", $id_libro);
    $stmt->execute();

    if ($stmt->rowCount() == 0) {
        echo "Libro no encontrado";
        exit;
    }

    $libro = $stmt->fetch(PDO::FETCH_ASSOC);

    $contenidoQR = "LIBRO:" . $libro["id_libro"];

    $urlQR = "https://api.qrserver.com/v1/create-qr-code/?size=500x500&margin=20&data=" . urlencode($contenidoQR);

} catch (PDOException $e) {
    echo "Error: " . $e->getMessage();
    exit;
}

?>

<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>QR Libro</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f6f8;
            text-align: center;
            padding: 30px;
        }

        .contenedor {
            background: white;
            max-width: 450px;
            margin: auto;
            padding: 25px;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0,0,0,0.08);
        }

        img {
            margin: 20px 0;
            border: 1px solid #ddd;
            padding: 10px;
            background: white;
        }

        a {
            display: inline-block;
            margin: 8px;
            padding: 10px 14px;
            background: #2f5d9e;
            color: white;
            text-decoration: none;
            border-radius: 5px;
        }

        .codigo {
            font-weight: bold;
            color: #333;
        }
    </style>
</head>
<body>

<div class="contenedor">
    <h1>Código QR del libro</h1>

    <p><strong>ID:</strong> <?php echo htmlspecialchars($libro["id_libro"]); ?></p>
    <p><strong>Título:</strong> <?php echo htmlspecialchars($libro["titulo"]); ?></p>

    <p class="codigo"><?php echo htmlspecialchars($contenidoQR); ?></p>

    <img src="<?php echo $urlQR; ?>" alt="QR del libro">

    <br>

    <a href="<?php echo $urlQR; ?>" target="_blank">Ver imagen QR</a>

    <a href="<?php echo $urlQR; ?>" download="qr_libro_<?php echo $libro["id_libro"]; ?>.png">
        Descargar QR
    </a>

    <br>

    <a href="../index.php">Volver al panel</a>
</div>

</body>
</html>