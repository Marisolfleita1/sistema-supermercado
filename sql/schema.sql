CREATE DATABASE IF NOT EXISTS supermercado_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_spanish_ci;
USE supermercado_db;

CREATE TABLE roles (
    nombre VARCHAR(20) PRIMARY KEY,
    venta  BOOLEAN NOT NULL,
    abm    BOOLEAN NOT NULL,
    kpis   BOOLEAN NOT NULL
);

CREATE TABLE usuarios (
    username      VARCHAR(20)  PRIMARY KEY,
    password_hash VARCHAR(255) NOT NULL,
    rol           VARCHAR(20)  NOT NULL,
    FOREIGN KEY (rol) REFERENCES roles(nombre)
);

CREATE TABLE productos (
    codigo  CHAR(8)       PRIMARY KEY,
    nombre  VARCHAR(100)  NOT NULL,
    marca   VARCHAR(50)   NOT NULL,
    grupo   ENUM('ALIMENTOS','BEBIDAS','LACTEOS','CARNES Y FIAMBRES',
                 'FRUTAS Y VERDURAS','PANADERÍA','CONGELADO','LIMPIEZA E HIGIENE') NOT NULL,
    tipo    VARCHAR(50)   NOT NULL,
    precio  DECIMAL(10,2) NOT NULL CHECK (precio > 0),
    stock   INT UNSIGNED  NOT NULL DEFAULT 0,
    activo  BOOLEAN GENERATED ALWAYS AS (stock > 0) STORED,
    UNIQUE (nombre, marca, grupo, tipo)          -- reemplaza el chequeo de "producto repetido"
);

CREATE TABLE facturas (
    id      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    fecha   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    usuario VARCHAR(20)   NOT NULL,
    total   DECIMAL(12,2) NOT NULL CHECK (total > 0),
    FOREIGN KEY (usuario) REFERENCES usuarios(username),
    INDEX idx_fecha (fecha)
);

CREATE TABLE items_factura (
    id_factura  INT UNSIGNED  NOT NULL,
    codigo      CHAR(8)       NOT NULL,
    cantidad    INT UNSIGNED  NOT NULL CHECK (cantidad > 0),
    precio_unit DECIMAL(10,2) NOT NULL CHECK (precio_unit > 0),
    subtotal    DECIMAL(12,2) GENERATED ALWAYS AS (cantidad * precio_unit) STORED,
    PRIMARY KEY (id_factura, codigo),
    FOREIGN KEY (id_factura) REFERENCES facturas(id),
    FOREIGN KEY (codigo)     REFERENCES productos(codigo)
);