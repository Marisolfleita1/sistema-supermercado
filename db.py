import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME"),
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


if __name__ == "__main__":
    conn = get_connection()                       # Abre la conexión
    print("Conectado:", conn.is_connected())      # Muestra True si conectó
    cur = conn.cursor()                           # Crea un cursor
    cur.execute("SELECT nombre FROM roles")       # Ejecuta una consulta
    print(cur.fetchall())                         # Trae y muestra todas las filas
    conn.close()                                  # Cierra la conexión