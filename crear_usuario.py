from repository_mysql import RepoUsuariosMySQL
from services import AuthService

auth = AuthService(RepoUsuariosMySQL())

username = input("Usuario: ")
password = input("Contraseña: ")
rol = input("Rol (Cajero/Supervisor/Gerente): ")

auth.crear_usuario(username, password, rol)
print("Usuario creado correctamente")