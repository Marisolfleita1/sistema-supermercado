

from dataclasses import dataclass
import re #para trabajar con regex

from datetime import datetime
from dataclasses import field

@dataclass   # Define una clase de datos y genera automáticamente métodos como __init__, __repr__ y __eq__. #E decorador que viene en el módulo dataclasses
class Producto: # Leimos que en realidad es estandar usar 1 guion y no 2(que usabamos para atrib privados)
    codigo:str 
    nombre:str 
    marca:str 
    grupo:str 
    tipo:str  
    precio:float
    stock:int 
    activo: bool = False

    def __post_init__(self):   
        self.codigo=self.codigo
        self.nombre = self.nombre
        self.marca = self.marca
        self.grupo = self.grupo
        self.tipo = self.tipo
        self.precio=self.precio
        self.stock=self.stock
        #self.activo= self.activo
        # igual todo ya se resolvió solo durante el __init__ generado por dataclass.Es decir, ac[a se podr[ia prescindir de pos init
        # Otro caso seria si, aca por ejemplo se pasara activo desde afuera se podria usar post init para validar que si stock no es cero y activo=False entonces lance error
        #El pos-init cobra sentido en la clase Rol
    @property
    def codigo(self):
        return self.__codigo         # getter

    @codigo.setter
    def codigo(self, valor):
        valor = valor.strip()
        if not valor:
            raise ValueError("Código no debe estar vacío")
    
        patron = r'[A-Z]{2} [A-Z]{2} [A-Z0-9]{2}'
        # fullmatch: comprueba que TODO el texto cumpla el patrón, de principio a fin no como re.match que solo alninicio.
        if re.fullmatch(patron, valor):
            self.__codigo = valor
        else:
            raise ValueError("Código inválido. Formato: AA BB 12")
    
    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        valor = valor.strip()
        if re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñ0-9 ]+", valor):
            self.__nombre=valor
        else:
            raise ValueError("El nombre solo puede contener letras, números y espacios, y no puede estar vacío.") 

    @property
    def marca(self):
        return self.__marca

    @marca.setter
    def marca(self, valor):
            valor = valor.strip()
            if valor:
                self.__marca=valor
            else:
                raise ValueError(f"la marca no puede estar vacía")    

    @property
    def grupo(self):
        return self.__grupo
    
    @grupo.setter
    def grupo(self, valor):
        valor = valor.strip()
        GRUPOS = [
            "ALIMENTOS",
            "BEBIDAS",
            "LACTEOS",
            "CARNES Y FIAMBRES",
            "FRUTAS Y VERDURAS",
            "PANADERÍA",
            "CONGELADO",
            "LIMPIEZA E HIGIENE"
        ]
        if valor in GRUPOS:
            self.__grupo=valor
        else:
            raise ValueError(f"Grupo inválido.")    
        
    @property
    def tipo(self):
        return self.__tipo
    
    @tipo.setter
    def tipo(self, valor):
        valor = valor.strip()
        if re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñ0-9 ]+", valor):
            self.__tipo=valor
        else:
            raise ValueError(f"El tipo no puede estar vacío")  
            
    @property
    def precio(self):
            return self.__precio

    @precio.setter
    def precio(self, valor):
        try:
            valor = float(valor)
        except ValueError:
            raise ValueError("El precio debe ser un número.")
        if valor <= 0:
            raise ValueError("El precio debe ser mayor que 0.")
        self.__precio = round(valor, 2)

    @property
    def stock(self):
        return self.__stock
    
    @stock.setter
    def stock(self, valor):
        try:
            valor = int(valor)
        except ValueError:
            raise ValueError("El stock debe ser un número entero")

        if valor < 0:
            raise ValueError("El stock no puede ser negativo")
        self.__stock=valor


    @property
    def activo(self):
        return self.__activo
    
    @activo.setter
    def activo(self, valor):
        """if valor is None:
                valor = self.stock > 0   # se autocalcula si no se especificó
            elif valor != (self.stock > 0):
                texto = "activo" if self.stock > 0 else "inactivo"
                raise ValueError(f"El producto debe ser marcado como {texto} ya que stock={self.stock}")"""
        self.__activo = self.stock>0
                           

        
#############################################################################################################################################

@dataclass
class Usuario:
    username:str
    password:str  
    rol:str

    def __post_init__(self):
        self.username=self.username
        self.password=self.password
        self.rol=self.rol

    @property
    def username(self):
        return self.__username

    @username.setter
    def username(self, valor):
        valor = valor.strip()
        if re.fullmatch(r"[A-Za-z ]{1,20}", valor):
            self.__username = valor
        else:
            raise ValueError("Username inválido. Solo permite letras y espacios (1 a 20 caracteres)")

    @property
    def password(self):
        return self.__password
    
    @password.setter
    def password(self,valor):
            if not valor.strip():
                raise ValueError('La contraseña no puede estar vacía')
            self.__password=valor

    @property
    def rol(self):
        return self.__rol
        
    @rol.setter
    def rol(self,valor):
        if not (valor=="Cajero" or valor=="Supervisor" or valor=="Gerente"):
            raise ValueError('El rol ingresado no existe')
        self.__rol=valor
        
#######################################################################################################################

@dataclass
class ItemFactura:
    codigo: str
    cantidad: int
    precio_unit: float

    def __post_init__(self):
        self.codigo = self.codigo
        self.cantidad = self.cantidad
        self.precio_unit = self.precio_unit

    @property
    def codigo(self):
        return self.__codigo

    @codigo.setter
    def codigo(self, valor):
        valor = valor.strip()
        if re.fullmatch(r'[A-Z]{2} [A-Z]{2} [A-Z0-9]{2}', valor):
            self.__codigo = valor
        else:
            raise ValueError("Código inválido. Formato: AA BB 12")

    @property
    def cantidad(self):
        return self.__cantidad

    @cantidad.setter
    def cantidad(self, valor):
        try:
            valor = int(valor)
        except (ValueError, TypeError):
            raise ValueError("La cantidad debe ser un número")
        if valor <= 0:
            raise ValueError("La cantidad debe ser mayor a cero")
        self.__cantidad = valor

    @property
    def precio_unit(self):
        return self.__precio_unit

    @precio_unit.setter
    def precio_unit(self, valor):
        try:
            valor = float(valor)
        except (ValueError, TypeError):
            raise ValueError("El precio por unidad debe ser un número")
        if valor <= 0:
            raise ValueError("El precio por unidad debe ser mayor a cero")
        self.__precio_unit = valor

    @property
    def subtotal(self):  # Se calcula, no se guarda: nunca queda desincronizado
        return round(self.cantidad * self.precio_unit, 2)

#######################################################################################################################

@dataclass
class Factura:
    usuario: str
    items: list[ItemFactura] = field(default_factory=list)
    id: int | None = None          # Lo asigna MySQL al guardar (AUTO_INCREMENT)
    fecha: datetime | None = None  # Lo asigna MySQL al guardar (DEFAULT CURRENT_TIMESTAMP)

    def agregar_item(self, item):
        """Si el producto ya está en la factura, suma la cantidad en vez de repetir la línea."""
        for i in self.items:
            if i.codigo == item.codigo:
                i.cantidad += item.cantidad
                return
        self.items.append(item)

    @property
    def total(self):
        return round(sum(i.subtotal for i in self.items), 2)

###########################################################################################################################

@dataclass
class Rol:
    nombre: str    #Cajero,Supervisor y Gerente son los nombres de rol
    venta: bool = field(init=False)
    abm: bool = field(init=False)
    kpis: bool = field(init=False)

    def __post_init__(self):

        permisos = {
            "Cajero": (True, False, False),
            "Supervisor": (True, True, False),
            "Gerente": (True, True, True)
        }

        self.venta, self.abm, self.kpis = permisos.get(      # Obtiene los permisos asociados al rol y asigna cada uno a su atributo.
            self.nombre,
            (False, False, False)                            # Si el rol no existe en el diccionario, todos los permisos se establecen en False
        )

    def puede(self):
        return [self.venta, self.abm, self.kpis]
   