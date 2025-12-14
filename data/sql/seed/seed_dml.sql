USE sillas;

-- ============================
-- CLIENTES
-- ============================
INSERT INTO Cliente (nombre, direccion, correo) VALUES
('Juan Pérez', 'Av. Centro 123', 'juan@mail.com'),
('Empresa ABC', 'Zona Industrial', 'contacto@abc.com'),
('María López', 'Calle Norte 45', 'maria@mail.com');

-- ============================
-- CLIENTES ESPECIALES
-- ============================
INSERT INTO ClienteParticular (idCliente, fechaNacimiento, CURP) VALUES
(1, '1998-05-10', 'CURPJUAN01'),
(3, '2000-09-20', 'CURPMARIA02');

INSERT INTO ClienteEmpresa (idCliente, razonSocial, RFC, contactoEmpresa) VALUES
(2, 'Empresa ABC SA de CV', 'ABC010203XX1', 'Carlos Gómez');

-- ============================
-- TELEFONOS
-- ============================
INSERT INTO Telefono (idCliente, numero) VALUES
(1, '5512345678'),
(1, '5598765432'),
(2, '5588888888'),
(3, '5577777777');

-- ============================
-- ARTICULOS
-- ============================
INSERT INTO Articulo
(nombre, estado, cantidadTotal, cantidadDisponible, cantidadEnUso, cantidadDanada, costoRenta)
VALUES
('Silla Plegable', 'Disponible', 100, 80, 15, 5, 25.00),
('Mesa Redonda', 'Disponible', 50, 40, 8, 2, 120.00),
('Mantel Blanco', 'Disponible', 200, 180, 15, 5, 15.00);

-- ============================
-- ARTICULOS ESPECIFICOS
-- ============================
INSERT INTO Silla (idArticulo, tipoSilla, material) VALUES
(1, 'Plegable', 'Plástico');

INSERT INTO Mesa (idArticulo, forma, capacidadPersonas, tamano) VALUES
(2, 'Redonda', 10, 'Grande');

INSERT INTO Accesorio (idArticulo, descripcion, fragilidad) VALUES
(3, 'Mantel de tela', 'Media');

-- ============================
-- PAQUETES
-- ============================
INSERT INTO Paquete (nombre, precioEspecial) VALUES
('Paquete Evento Chico', 300.00),
('Paquete Evento Grande', 800.00);

INSERT INTO PaqueteArticulo (idPaquete, idArticulo, cantidad) VALUES
(1, 1, 10),
(1, 2, 2),
(2, 1, 30),
(2, 2, 5),
(2, 3, 20);

-- ============================
-- PEDIDOS
-- ============================
INSERT INTO Pedido
(idCliente, fechaPedido, fechaEvento, fechaEntrega, fechaDevolucion, montoTotal)
VALUES
(1, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 7 DAY), CURDATE(), DATE_ADD(CURDATE(), INTERVAL 8 DAY), 500.00),
(2, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 10 DAY), CURDATE(), DATE_ADD(CURDATE(), INTERVAL 11 DAY), 1200.00);

-- ============================
-- DETALLES DE PEDIDO
-- ============================
INSERT INTO DetallePedido (idPedido, idArticulo, cantidad) VALUES
(1, 1, 10),
(1, 2, 2),
(2, 1, 20),
(2, 3, 15);

INSERT INTO PedidoPaquete (idPedido, idPaquete, cantidad) VALUES
(1, 1, 1),
(2, 2, 1);

INSERT INTO DetallePedidoPaquete (idPedido, idPaquete, cantidad) VALUES
(1, 1, 1),
(2, 2, 1);

-- ============================
-- PAGOS
-- ============================
INSERT INTO Pago (idPedido, fechaPago, monto, estadoPago) VALUES
(1, CURDATE(), 500.00, 'Pagado'),
(2, CURDATE(), 600.00, 'Parcial');

-- ============================
-- USUARIOS
-- ============================
INSERT INTO Usuario (nombreUsuario, contrasena, rol) VALUES
('admin', 'admin123', 'admin'),
('empleado1', 'empleado123', 'empleado');
