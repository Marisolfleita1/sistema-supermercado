# Sistema de Supermercado

Aplicación de escritorio para la gestión de un supermercado: ventas, stock, indicadores y recomendaciones, con control de acceso por roles.

## Funcionalidades
- **Login con roles** (Cajero, Supervisor, Gerente), con permisos distintos para cada uno.
- **Ventas**: carrito, emisión de factura y ticket.
- **Gestión de stock (ABM)**: alta y edición de productos.
- **KPIs**: unidades vendidas por grupo y top 5 de productos por ingresos, con gráficos.
- **Recomendaciones**: productos con stock bajo, lácteos sin rotación y sugerencias según fechas especiales.

## Tecnologías
- Python 3 · Tkinter · Matplotlib
- MySQL 8
- bcrypt · python-dotenv · mysql-connector-python

## Decisiones de diseño
- **Arquitectura en capas**: modelo, repositorios, servicios e interfaz separados.
- **Ventas en una transacción**: la factura, sus ítems y el descuento de stock se guardan juntos; si algo falla, se hace rollback.
- **Control de stock concurrente**: el stock se verifica y descuenta en un único `UPDATE`, sin quedar negativo.
- **Columnas generadas**: `activo` (según el stock) y `subtotal` los calcula MySQL.
- **Integridad**: claves foráneas, `CHECK` y `UNIQUE` en la base de datos.
- **Seguridad**: contraseñas con bcrypt, consultas parametrizadas y credenciales en `.env`.
- **KPIs con SQL**: agregaciones con `JOIN`, `GROUP BY` y `SUM` en lugar de recorrer datos en Python.
## Requisitos
- Windows (la aplicación usa `winsound`)
- Python 3.10 o superior
- MySQL 8.0.16 o superior

## Instalación
1. Instalar dependencias:
   ```
   pip install -r requirements.txt
   ```
2. Ejecutar en MySQL `sql/schema.sql` y luego `sql/seed.sql`.
3. Crear un archivo `.env` en la raíz:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=tu_usuario
   DB_PASSWORD=tu_contraseña
   DB_NAME=supermercado_db
   ```
4. Crear un usuario:
   ```
   python crear_usuario.py
   ```
5. Ejecutar:
   ```
   python main.py
   ```

## Autoras
Proyecto desarrollado en equipo por:
- **Marisol Victoria Fleita** – [GitHub](https://github.com/Marisolfleita1)
- **Johana Agustina Gessinger** – [GitHub](https://github.com/JohanaGessinger)