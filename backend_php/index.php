<?php

require_once "config/database.php";

$database = new Database();
$conn = $database->getConnection();

if (!$conn) {
    die("Error al conectar con la base de datos");
}

try {
    $stmtLibros = $conn->prepare("SELECT * FROM libros ORDER BY id_libro DESC");
    $stmtLibros->execute();
    $libros = $stmtLibros->fetchAll(PDO::FETCH_ASSOC);

    $stmtUsuarios = $conn->prepare("SELECT id_usuario, nombre, email, rol FROM usuarios ORDER BY id_usuario DESC");
    $stmtUsuarios->execute();
    $usuarios = $stmtUsuarios->fetchAll(PDO::FETCH_ASSOC);

    $stmtPrestamos = $conn->prepare("
        SELECT 
            p.id_prestamo,
            u.nombre AS nombre_usuario,
            l.titulo AS titulo_libro,
            p.fecha_prestamo
        FROM prestamos p
        INNER JOIN usuarios u ON p.id_usuario = u.id_usuario
        INNER JOIN libros l ON p.id_libro = l.id_libro
        WHERE p.activo = 1
        ORDER BY p.id_prestamo DESC
    ");
    $stmtPrestamos->execute();
    $prestamos = $stmtPrestamos->fetchAll(PDO::FETCH_ASSOC);

} catch (PDOException $e) {
    die("Error al cargar datos: " . $e->getMessage());
}

function mostrarDisponible($valor) {
    return $valor == 1 ? "Sí" : "No";
}

?>

<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Panel Biblioteca</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f4f6f8;
            margin: 0;
            padding: 20px;
        }

        h1 {
            color: #222;
        }

        h2 {
            margin-top: 30px;
            color: #333;
        }

        .contenedor {
            max-width: 1100px;
            margin: auto;
            background: white;
            padding: 25px;
            border-radius: 8px;
            box-shadow: 0 0 10px rgba(0,0,0,0.08);
        }

        .resumen {
            display: flex;
            gap: 15px;
            margin-bottom: 25px;
        }

        .tarjeta {
            flex: 1;
            background: #e9f1ff;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }

        .tarjeta strong {
            display: block;
            font-size: 28px;
            margin-bottom: 5px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 12px;
        }

        th, td {
            border: 1px solid #ddd;
            padding: 9px;
            text-align: left;
        }

        th {
            background: #2f5d9e;
            color: white;
        }

        tr:nth-child(even) {
            background: #f9f9f9;
        }

        .disponible-si {
            color: green;
            font-weight: bold;
        }

        .disponible-no {
            color: red;
            font-weight: bold;
        }

        .enlaces {
            margin-bottom: 20px;
        }

        .enlaces a {
            display: inline-block;
            margin-right: 10px;
            padding: 8px 12px;
            background: #2f5d9e;
            color: white;
            text-decoration: none;
            border-radius: 5px;
        }

        .vacio {
            color: #777;
            font-style: italic;
        }
    </style>
</head>
<body>

<div class="contenedor">
    <h1>Panel básico - Sistema de Biblioteca</h1>

    <div class="enlaces">
        <a href="api/libros.php" target="_blank">API Libros</a>
        <a href="api/usuarios.php" target="_blank">API Usuarios</a>
        <a href="api/prestamos.php" target="_blank">API Préstamos</a>
    </div>

    <div class="resumen">
        <div class="tarjeta">
            <strong><?php echo count($libros); ?></strong>
            Libros registrados
        </div>

        <div class="tarjeta">
            <strong><?php echo count($usuarios); ?></strong>
            Usuarios registrados
        </div>

        <div class="tarjeta">
            <strong><?php echo count($prestamos); ?></strong>
            Préstamos activos
        </div>
    </div>

    <h2>Libros</h2>

    <?php if (count($libros) > 0): ?>
        <table>
            <tr>
                <th>ID</th>
                <th>Título</th>
                <th>Autor</th>
                <th>Año</th>
                <th>Disponible</th>
                <th>QR</th>
            </tr>

            <?php foreach ($libros as $libro): ?>
                <tr>
                    <td><?php echo $libro["id_libro"]; ?></td>
                    <td><?php echo htmlspecialchars($libro["titulo"]); ?></td>
                    <td><?php echo htmlspecialchars($libro["autor"]); ?></td>
                    <td><?php echo $libro["anio"]; ?></td>
                    <td>
                        <?php if ($libro["disponible"] == 1): ?>
                            <span class="disponible-si">Sí</span>
                        <?php else: ?>
                            <span class="disponible-no">No</span>
                        <?php endif; ?>
                    </td>
                    <td>
                        <a href="api/qr_libro.php?id_libro=<?php echo $libro["id_libro"]; ?>" target="_blank">
                        Ver QR
                        </a>
                    </td>
                </tr>
            <?php endforeach; ?>
        </table>
    <?php else: ?>
        <p class="vacio">No hay libros registrados.</p>
    <?php endif; ?>


    <h2>Usuarios</h2>

    <?php if (count($usuarios) > 0): ?>
        <table>
            <tr>
                <th>ID</th>
                <th>Nombre</th>
                <th>Email</th>
                <th>Rol</th>
            </tr>

            <?php foreach ($usuarios as $usuario): ?>
                <tr>
                    <td><?php echo $usuario["id_usuario"]; ?></td>
                    <td><?php echo htmlspecialchars($usuario["nombre"]); ?></td>
                    <td><?php echo htmlspecialchars($usuario["email"]); ?></td>
                    <td><?php echo htmlspecialchars($usuario["rol"]); ?></td>
                </tr>
            <?php endforeach; ?>
        </table>
    <?php else: ?>
        <p class="vacio">No hay usuarios registrados.</p>
    <?php endif; ?>


    <h2>Préstamos activos</h2>

    <?php if (count($prestamos) > 0): ?>
        <table>
            <tr>
                <th>ID préstamo</th>
                <th>Usuario</th>
                <th>Libro</th>
                <th>Fecha préstamo</th>
            </tr>

            <?php foreach ($prestamos as $prestamo): ?>
                <tr>
                    <td><?php echo $prestamo["id_prestamo"]; ?></td>
                    <td><?php echo htmlspecialchars($prestamo["nombre_usuario"]); ?></td>
                    <td><?php echo htmlspecialchars($prestamo["titulo_libro"]); ?></td>
                    <td><?php echo $prestamo["fecha_prestamo"]; ?></td>
                </tr>
            <?php endforeach; ?>
        </table>
    <?php else: ?>
        <p class="vacio">No hay préstamos activos.</p>
    <?php endif; ?>

</div>

</body>
</html>