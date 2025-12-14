-- =========================================================
-- Base de datos: Sillas y Mesas Hernández
-- Ejercicio 3: Operaciones DML Avanzadas
-- =========================================================

-----------------------------------------------------------------------------------------------------------------------------

-- ============================
-- OPERACIONES SELECT
-- ============================

SELECT 
    c.nombre AS cliente,
    p.idPedido,
    a.nombre AS articulo,
    dp.cantidad,
    a.costoRenta
FROM Pedido p
JOIN Cliente c ON p.idCliente = c.idCliente
JOIN DetallePedido dp ON p.idPedido = dp.idPedido
JOIN Articulo a ON dp.idArticulo = a.idArticulo;


SELECT 
    c.nombre,
    (SELECT COUNT(*) 
     FROM Pedido p 
     WHERE p.idCliente = c.idCliente) AS total_pedidos
FROM Cliente c;


SELECT 
    a.nombre,
    SUM(dp.cantidad) AS total_rentado
FROM DetallePedido dp
JOIN Articulo a ON dp.idArticulo = a.idArticulo
GROUP BY a.idArticulo
HAVING total_rentado > 10;


SELECT 
    c.nombre,
    p.idPedido,
    ROW_NUMBER() OVER (PARTITION BY c.idCliente ORDER BY p.fechaPedido) AS pedido_num
FROM Pedido p
JOIN Cliente c ON p.idCliente = c.idCliente;


SELECT 
    a.nombre,
    SUM(dp.cantidad) AS total_rentas,
    RANK() OVER (ORDER BY SUM(dp.cantidad) DESC) AS ranking
FROM DetallePedido dp
JOIN Articulo a ON dp.idArticulo = a.idArticulo
GROUP BY a.idArticulo;


SELECT nombre FROM Cliente
UNION
SELECT nombreUsuario FROM Usuario;


WITH Totales AS (
    SELECT 
        idPedido,
        SUM(cantidad) AS total_articulos
    FROM DetallePedido
    GROUP BY idPedido
)
SELECT 
    p.idPedido,
    t.total_articulos
FROM Pedido p
JOIN Totales t ON p.idPedido = t.idPedido;


SELECT 
    nombre,
    cantidadDisponible,
    CASE
        WHEN cantidadDisponible = 0 THEN 'Agotado'
        WHEN cantidadDisponible < 5 THEN 'Poco stock'
        ELSE 'Disponible'
    END AS estado_stock
FROM Articulo;


SELECT 
    MONTH(fechaPedido) AS mes,
    COUNT(*) AS total_pedidos
FROM Pedido
GROUP BY mes
ORDER BY mes;


SELECT *
FROM Cliente
WHERE correo REGEXP '@example\\.com$';


-----------------------------------------------------------------------------------------------------------------------------

-- ============================
-- OPERACIONES INSERT
-- ============================

INSERT INTO ClienteEmpresa (idCliente, razonSocial, RFC, contactoEmpresa)
SELECT idCliente, 'Eventos Hernández SA', 'EHN010203ABC', 'Juan Pérez'
FROM Cliente
WHERE correo = 'cliente_ikjtjp@example.com';

INSERT INTO Articulo (nombre, costoRenta, cantidadTotal, cantidadDisponible)
VALUES
('Silla plegable', 25.00, 100, 100),
('Mesa redonda', 80.00, 20, 20),
('Mantel blanco', 15.00, 50, 50);

INSERT INTO Pedido (idCliente, fechaPedido, fechaEvento, montoTotal)
SELECT 1, CURDATE(), '2025-12-14',
SUM(dp.cantidad * a.costoRenta)
FROM DetallePedido dp
JOIN Articulo a ON dp.idArticulo = a.idArticulo
WHERE dp.idPedido = 1;

-----------------------------------------------------------------------------------------------------------------------------

-- ============================
-- OPERACIONES UPDATE
-- ============================

UPDATE Articulo a
JOIN DetallePedido dp ON a.idArticulo = dp.idArticulo
SET a.cantidadDisponible = a.cantidadDisponible - dp.cantidad,
a.cantidadEnUso = a.cantidadEnUso + dp.cantidad
WHERE dp.idPedido = 1;

UPDATE Articulo
SET estado = CASE
WHEN cantidadDisponible = 0 THEN 'No disponible'
WHEN cantidadDanada > 0 THEN 'Revisión'
ELSE 'Disponible'
END;

UPDATE Articulo
SET costoRenta = costoRenta * 1.10;

-----------------------------------------------------------------------------------------------------------------------------

-- ============================
-- OPERACIONES DELETE
-- ============================

DELETE FROM Pedido
WHERE idPedido NOT IN (
SELECT DISTINCT idPedido FROM Pago
);

DELETE t
FROM Telefono t
LEFT JOIN Cliente c ON t.idCliente = c.idCliente
WHERE c.idCliente IS NULL;

ALTER TABLE Articulo ADD activo BOOLEAN DEFAULT TRUE;
UPDATE Articulo
SET activo = FALSE
WHERE cantidadTotal = 0;
-----------------------------------------------------------------------------------------------------------------------------

-- ============================
-- TRANSACCIONES
-- ============================

START TRANSACTION;

INSERT INTO Pedido (idCliente, fechaPedido, fechaEvento)
VALUES (1, CURDATE(), '2025-12-14');

COMMIT;


START TRANSACTION;
-- Inserción válida
INSERT INTO Pago (idPedido, fechaPago, monto)
VALUES (1, CURDATE(), 500.00);
SAVEPOINT sp_pago;
-- Segunda inserción válida
INSERT INTO Pago (idPedido, fechaPago, monto)
VALUES (1, CURDATE(), 300.00);
-- Cancelamos la segunda operación
ROLLBACK TO SAVEPOINT sp_pago;
COMMIT;


SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
START TRANSACTION;
SELECT * FROM Pedido WHERE idPedido = 1;
COMMIT;