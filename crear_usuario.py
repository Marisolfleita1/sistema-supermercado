from repository_mysql import RepoUsuariosMySQL,RepoRolesMySQL
from services import AuthService

auth = AuthService(RepoUsuariosMySQL(),RepoRolesMySQL())

username = input("Usuario: ")
password = input("Contraseña: ")
rol = input("Rol (Cajero/Supervisor/Gerente): ")

auth.crear_usuario(username, password, rol)
print("Usuario creado correctamente")