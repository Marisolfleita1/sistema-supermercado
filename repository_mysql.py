import mysql.connector
from db import get_connection
from model import Usuario, Producto,Rol

from exceptions import StockInsuficienteError


class RepoUsuariosMySQL:

    def get(self, username):
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT username, password_hash, rol FROM usuarios WHERE username = %s",
                (username,)
            )
            row = cur.fetchone()
        finally:
            conn.close()

        if row is None:
            return None
        return Usuario(username=row["username"], password=row["password_hash"], rol=row["rol"])

    def add(self, u):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO usuarios (username, password_hash, rol) VALUES (%s, %s, %s)",
                (u.username, u.password, u.rol)
            )
            conn.commit()
        except mysql.connector.IntegrityError:
            raise ValueError(f"username duplicado: {u.username}")
        finally:
            conn.close()

class RepoProductosMySQL:
    def _a_producto(self, row): 
        return Producto(
            codigo=row["codigo"],
            nombre=row["nombre"],
            marca=row["marca"],
            grupo=row["grupo"],
            tipo=row["tipo"],
            precio=row["precio"],
            stock=row["stock"],
            activo=bool(row["activo"]))

    def listar(self):
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT codigo, nombre, marca, grupo, tipo, precio, stock, activo FROM productos"
            )
            rows = cur.fetchall()
        finally:
            conn.close()        
        return [self._a_producto(r) for r in rows]

        
    def get(self, codigo):
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT codigo, nombre, marca, grupo, tipo, precio, stock, activo FROM productos WHERE codigo = %s",
                (codigo,)
            )
            row = cur.fetchone()
        finally:
            conn.close()

        if row is None:
            return None
        return self._a_producto(row)

    def add(self, p):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO productos (codigo, nombre, marca, grupo, tipo, precio, stock) VALUES (%s, %s, %s,%s, %s, %s,%s)",
                (p.codigo, p.nombre, p.marca, p.grupo, p.tipo, p.precio, p.stock)
            )
            conn.commit()
        except mysql.connector.IntegrityError:
            raise ValueError(f"producto duplicado: {p.codigo}")
        finally:
            conn.close()

    def update(self, p):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(
                "UPDATE productos set precio=%s, stock=%s"
                " where codigo=%s",
                (p.precio, p.stock,p.codigo)
            )
            conn.commit()
        finally:
            conn.close()

class RepoFacturasMySQL:
    def registrar_venta(self, factura):
        """Guarda la factura, sus ítems y descuenta el stock en UNA transacción."""
        conn = get_connection()
        try:
            conn.start_transaction()
            cur = conn.cursor()

            # 1) Factura: el id lo genera MySQL (AUTO_INCREMENT)
            cur.execute(
                "INSERT INTO facturas (usuario, total) VALUES (%s, %s)",
                (factura.usuario, factura.total)
            )
            id_factura = cur.lastrowid

            for item in factura.items:
                # 2) Descuenta stock solo si alcanza
                cur.execute(
                    "UPDATE productos SET stock = stock - %s WHERE codigo = %s AND stock >= %s",
                    (item.cantidad, item.codigo, item.cantidad)
                )
                if cur.rowcount == 0:
                    raise StockInsuficienteError(f"Stock insuficiente para el producto {item.codigo}")

                # 3) Ítem de la factura (el subtotal lo calcula MySQL)
                cur.execute(
                    "INSERT INTO items_factura (id_factura, codigo, cantidad, precio_unit) "
                    "VALUES (%s, %s, %s, %s)",
                    (id_factura, item.codigo, item.cantidad, item.precio_unit)
                )

            conn.commit()
            factura.id = id_factura   # Se asigna recién cuando la venta quedó guardada
            return factura.id
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


class RepoReportesMySQL:

    def _consultar(self, sql, params):  # Ejecuta un SELECT y devuelve todas las filas
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            conn.close()

    def cantidad_por_grupo(self, desde, hasta):
        rows = self._consultar(
            "SELECT p.grupo, SUM(i.cantidad) "
            "FROM items_factura i "
            "JOIN facturas f ON f.id = i.id_factura "
            "JOIN productos p ON p.codigo = i.codigo "
            "WHERE f.fecha >= %s AND f.fecha < %s + INTERVAL 1 DAY "
            "GROUP BY p.grupo",
            (desde, hasta)
        )
        return {grupo: int(total) for grupo, total in rows}

    def top_productos(self, desde, hasta, limite):
        rows = self._consultar(
            "SELECT p.nombre, SUM(i.subtotal) AS ingresos, p.codigo, p.marca, p.grupo, p.tipo "
            "FROM items_factura i "
            "JOIN facturas f ON f.id = i.id_factura "
            "JOIN productos p ON p.codigo = i.codigo "
            "WHERE f.fecha >= %s AND f.fecha < %s + INTERVAL 1 DAY "
            "GROUP BY p.codigo "
            "ORDER BY ingresos DESC "
            "LIMIT %s",
            (desde, hasta, limite)
        )
        return [(nombre, float(ingresos), codigo, marca, grupo, tipo)
                for nombre, ingresos, codigo, marca, grupo, tipo in rows]

    def cantidades_vendidas_ultimos_dias(self, dias):
        rows = self._consultar(
            "SELECT i.codigo, SUM(i.cantidad) "
            "FROM items_factura i "
            "JOIN facturas f ON f.id = i.id_factura "
            "WHERE f.fecha >= CURDATE() - INTERVAL %s DAY "
            "GROUP BY i.codigo",
            (dias,)
        )
        return {codigo: int(cant) for codigo, cant in rows}

class RepoRolesMySQL:

    def get(self, nombre):
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT nombre, venta, abm, kpis FROM roles WHERE nombre = %s",
                (nombre,)
            )
            row = cur.fetchone()
        finally:
            conn.close()

        if row is None:
            return None
        return Rol(
            nombre=row["nombre"],
            venta=bool(row["venta"]),
            abm=bool(row["abm"]),
            kpis=bool(row["kpis"])
        )