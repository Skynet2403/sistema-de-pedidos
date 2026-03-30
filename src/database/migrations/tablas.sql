-- Crear la base de datos
CREATE DATABASE sistema_pedidos;

-- Usar la base de datos
USE sistema_pedidos;
-- drop database sistema_pedidos;

-- Tabla de clientes
CREATE TABLE clientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    telefono VARCHAR(15) NOT NULL,
    deuda FLOAT NOT NULL,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de pagos (historial de pagos)
-- drop table pagos;
CREATE TABLE pagos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT NOT NULL,
    monto DECIMAL(10, 2) NOT NULL, -- Monto del pago
    tipo_pago ENUM('Abono', 'Incremento') NOT NULL, -- Tipo de pago (si es abonar o incrementar)
    fecha_pago TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Fecha del pago
    FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE
);

-- Tabla de pedidos
-- drop table pedidos;
CREATE TABLE pedidos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT NOT NULL,
    producto VARCHAR(100) NOT NULL,
    cantidad INT NOT NULL,
    precio FLOAT NOT NULL,
    total FLOAT NOT NULL,
    fecha_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    estado ENUM('Pendiente', 'Completado', 'Proceso') DEFAULT 'Pendiente',
    FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE
);

-- Tabla de tickets (historial)
-- Eliminar la tabla tickets si existe
DROP TABLE IF EXISTS tickets;

-- Crear la nueva tabla tickets
CREATE TABLE tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT NOT NULL,
    total DECIMAL(10, 2) NOT NULL,
    fecha_ticket TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_cliente) REFERENCES clientes(id) ON DELETE CASCADE
);

-- Crear la tabla intermedia para pedidos en tickets
CREATE TABLE ticket_pedidos (
    id_ticket INT NOT NULL,
    id_pedido INT NOT NULL,
    PRIMARY KEY (id_ticket, id_pedido),
    FOREIGN KEY (id_ticket) REFERENCES tickets(id) ON DELETE CASCADE,
    FOREIGN KEY (id_pedido) REFERENCES pedidos(id) ON DELETE CASCADE
);


-- Tabla para productos
 drop table productos;
CREATE TABLE productos (
	id INT AUTO_INCREMENT PRIMARY KEY,
	nombre VARCHAR(100) NOT NULL,
	precio DECIMAL(10, 2) NOT NULL
 );


-- Crear el usuario
CREATE USER 'admin'@'localhost' IDENTIFIED BY 'admin';
GRANT ALL PRIVILEGES ON sistema_pedidos.* TO 'admin'@'localhost';
FLUSH PRIVILEGES;

-- Verificar los permisos
SHOW GRANTS FOR 'admin'@'localhost';

use sistema_pedidos;
-- Validar las insercciones
SELECT * FROM clientes;

-- Validar pedidos
SELECT * FROM pedidos;

-- Validar abonos
SELECT * FROM pagos;

-- Validar productos
SELECT * FROM productos;

-- Validar tickets
SELECT * FROM tickets;
select * from ticket_pedidos;

-- cambiar pedidos de Proceso a Pendiente
-- SET SQL_SAFE_UPDATES = 0;
-- UPDATE pedidos
-- SET estado = 'Pendiente'
-- WHERE estado = 'Proceso';
-- SET SQL_SAFE_UPDATES = 1;

SELECT 
    c.nombre AS nombre_cliente,
    p.monto,
    p.tipo_pago,
    p.fecha_pago
FROM pagos p
JOIN clientes c ON p.id_cliente = c.id
WHERE p.id_cliente = 1;

DESCRIBE pedidos;
SET GLOBAL sql_mode = 'NO_ENGINE_SUBSTITUTION';
SET SESSION sql_mode = 'NO_ENGINE_SUBSTITUTION';




INSERT INTO pedidos (id_cliente, producto, cantidad, precio, total) 
VALUES (1, 'Ejemplo Producto', 2, 50, 100);

select * from pedidos;
SELECT COUNT(*) FROM pedidos;



-- Modificar la tabla de clientes para hacer una clave compuesta
ALTER TABLE clientes 
ADD CONSTRAINT unique_nombre_telefono UNIQUE (nombre, telefono);




INSERT INTO clientes (nombre, telefono, deuda) 
VALUES ('Ventas en local', '0', 0);


INSERT INTO productos (nombre, precio) VALUES
('Chicharo', 15),
('Arp Ejote', 20),
('Menta', 18),
('Albahaca', 25),
('Habanero', 30),
('Manzana', 40),
('Papita Cambray', 22),
('Berenjena', 18),
('Nopal', 12),
('Papalo', 10),
('Plátano', 15),
('Hoja Santa', 12),
('Hoja De Olor', 12),
('Manzanilla', 18),
('Zetas', 50),
('Chicorias', 30),
('Haba', 18),
('Cúrcuma', 30),
('Jengibre', 28),
('Huazontle', 25),
('Navo', 22),
('Colinavo', 18),
('Yuca', 14),
('Poro', 18),
('Romero', 28),
('Ruda', 25),
('Perejil', 12),
('Apio', 20),
('Coliflor', 20),
('Espinaca', 18),
('Rábano', 14),
('Tés', 30),
('Pares', 18),
('Col Morado', 20),
('Repollo', 18),
('Cenizo', 22),
('Epazote', 12),
('Hierbas', 20),
('Berro', 18),
('Betabel', 18),
('Italiana', 25),
('Sangría', 30),
('Orejona', 35),
('Calabaza Bola', 18),
('Calabaza Larga', 20),
('Vainas', 25),
('Verdolaga', 18),
('Serrano', 30),
('Jalapeño', 25),
('Húngaro', 35),
('Caloros', 22),
('Poblanos', 25),
('Morron Surtido', 30),
('Arándanos', 80),
('Frambuesa', 90),
('Zarzamora', 85);
