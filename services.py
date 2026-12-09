import bcrypt
from model import *
from datetime import datetime, timedelta, date
import math
from exceptions import *

class AuthService:
    def __init__(self, repo_usuarios,repo_roles):
        self.repo = repo_usuarios
        self.repo_roles=repo_roles
        self.usuario_actual = None #Guarda el usuario actual del sistrema

    def crear_usuario(self, username: str, password: str, rol: str):
        hash_pass = self._hash(password)   # Genera el hash de la contraseña utilizando SHA-256.

        usuario =Usuario(username,hash_pass,rol)  #Crea el usuario instanciando clase "Usuario"

        self.repo.add(usuario)  #Guarda el usuario en el CSV
        return usuario

##############################
    def _hash(self, password):  # Genera el hash de la contraseña con bcrypt (incluye sal aleatoria)
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    
    def login(self, username, password):
        u = self.repo.get(username)  # Busca solo ese usuario en la base
        if u and bcrypt.checkpw(password.encode("utf-8"), u.password.encode("utf-8")):
            self.usuario_actual = u
            return True
        return False
#############
    
    def puede(self):
        rol=self.repo_roles.get(self.usuario_actual.rol)
        return rol.puede()  #usa el metodo puede(el que está definido en el modelo) del objeto para devolver las acciones que puede hacer
    
###################################################################################################################3333


class VentasService:
    def __init__(self,repo_productos,repo_facturas):
        self.repo_productos=repo_productos
        self.repo_facturas=repo_facturas
        self.items=[]  #Para ir guardando los items que se van agregando al carrito
        self.total=0  #Total para la factura

    def agregar_items(self, codigo, cant):
        self._validar_campos_obligatorios(codigo, cant)
        cant = self._validar_cantidad(cant)

        p = self.repo_productos.get(codigo)
        if p is None:
            raise ProductoNoEncontradoError("El codigo de producto no se encuentra en el stock")
        
        cant_en_carrito = self._cantidad_en_carrito(codigo)

        if p.stock < cant_en_carrito + cant:
            raise StockInsuficienteError(
                f"No hay stock suficiente, stock disponible: {p.stock - cant_en_carrito}"
            )

        subtotal = p.precio * cant
        self.items.append([p.codigo, cant, p.precio, subtotal])
        self.total += subtotal

        return {
            'codigo': p.codigo,
            'nombre': p.nombre,
            'marca': p.marca,
            'grupo': p.grupo,
            'tipo': p.tipo,
            'precio unitario': p.precio,
            'cantidad': cant,
            'sub total': subtotal,
        }

    def _cantidad_en_carrito(self, codigo):
        return sum(item[1] for item in self.items if item[0] == codigo)

    def _validar_campos_obligatorios(self, codigo, str_cant):
        if not codigo:
            raise CampoVacioError("El campo 'codigo' no puede estar vacío")
        if not str_cant:
            raise CampoVacioError("El campo 'cantidad' no puede estar vacío")

    def _validar_cantidad(self, str_cant):
        try:
            cant = int(str(str_cant).strip())
        except ValueError:
            raise TipoDatoError("La cantidad debe ser un número entero válido")
        if cant <= 0:
            raise RangoInvalidoError("La cantidad debe ser mayor a cero")
        return cant


    def eliminar_item(self,codigo,cant):
        self._validar_campos_obligatorios(codigo, cant)
        cant = self._validar_cantidad(cant)
        for item in self.items:
            if item[0]==codigo:
                if item[1]==cant: #Porque podria haberse agregado el mismo producto en mas de una linea
                    self.items.remove(item)  
                    self.total= self.total-item[3] #actualiza el total, restando lo que corresponde
                    break


    def emitir_factura(self, usuario_actual):
        if not self.items:
            raise CarritoVacioError('No tiene productos en el carrito')

        factura = Factura(usuario=usuario_actual)
        for codigo, cant, precio, subtotal in self.items:
            factura.agregar_item(ItemFactura(codigo=codigo, cantidad=cant, precio_unit=precio))

        self.repo_facturas.registrar_venta(factura)

        self.items = []   # Vacía el carrito solo si la venta se guardó bien
        self.total = 0
        return factura

 #####################################################################################################################
class ABMservice:
    def __init__(self,repo_productos):
        self.repo_productos=repo_productos

    def alta(self,nombre,marca,grupo,tipo,precio,stock):
        campos = {
            "Nombre": nombre,
            "Marca": marca,
            "Grupo": grupo,
            "Tipo": tipo,
            "Precio": precio,
            "Stock": stock
        }

        for clave, valor in campos.items():  # Verifica que ningún campo obligatorio esté vacío.
            self._validar_campos_obligatorios(clave,valor)

        stock=self._validar_cantidad_int("stock",stock)
        precio=self._validar_cantidad_float("precio",precio)
        
        #validamos que no se agregue un producto repetido y validamos qu eno se repitan codigos
        codigo_en_proceso=marca[:2]+" "+grupo[:2]+" "  
        contador_prod=0
        for p in self.repo_productos.listar():
            if p.nombre==nombre and p.marca==marca and p.grupo==grupo and p.tipo==tipo:
                raise ProductoRepetidoError("El producto ya está en el stock")
            else:
                if p.codigo[:6]==codigo_en_proceso:
                    contador_prod=contador_prod+1
        if contador_prod==0:
            codigo=codigo_en_proceso+"00"
        else:
            codigo=codigo_en_proceso+str(contador_prod).zfill(2) #zfill(2) “rellenar con ceros a la izquierda hasta tener 2 caracteres”


        #vemos lo de activo si hay stock al crear prod
        if stock>0:
            activo=True
        else:
            activo=False

        texto_estado = "Activo" if activo else "Sin stock"

        # Instancia el objeto Producto y ejecuta sus validaciones.
        p=Producto(
            codigo=codigo,
            nombre=nombre,
            marca=marca,
            grupo=grupo,
            tipo=tipo,
            precio=precio,
            stock=stock,
            activo=activo)

        #persiste en csv si el producto no esta duplicado
        self.repo_productos.add(p)

        detalles_prod=[(codigo,nombre,marca,grupo,tipo,precio,stock,texto_estado)]
        return detalles_prod


    
    def guardar_edicion(self,codigo,nombre,marca,grupo,tipo,precio,stock):        
        self._validar_campos_obligatorios("precio",precio)
        self._validar_campos_obligatorios("stock",stock)
        stock=self._validar_cantidad_int("stock",stock)
        precio=self._validar_cantidad_float("precio",precio)

        activo = stock > 0 # Actualiza el estado del producto según el stock disponible.

        texto_estado = "Activo" if activo else "inactivo"

        p=Producto(     # Instancia un nuevo objeto Producto con los datos modificados.
        codigo=codigo,
        nombre=nombre,
        marca=marca,  
        grupo=grupo,
        tipo=tipo,
        precio=float(precio),
        stock=stock,
        activo=activo)

        self.repo_productos.update(p)     # Actualiza el producto en el repositorio CSV.

        lista_detalles=[(p.codigo,p.nombre,p.marca,p.grupo,p.tipo,p.precio,p.stock,texto_estado)]
        return lista_detalles
            
    def _validar_campos_obligatorios(self, nombre_campo,valor_campo):
            if not valor_campo:
                raise CampoVacioError(f"El campo '{nombre_campo}' no puede estar vacío")
    
    def _validar_cantidad_int(self,nombre_campo,cant):
        try:
            cant = int(str(cant).strip())
        except ValueError:
            raise TipoDatoError(f"{nombre_campo} debe ser un número entero válido")
        if cant < 0:
            raise RangoInvalidoError(f"{nombre_campo} no puede ser negativo")
        return cant

    def _validar_cantidad_float(self,nombre_campo, cant):
        try:
            cant = float(str(cant).strip())
        except (ValueError, TypeError):
            raise TipoDatoError(f"{nombre_campo} debe ser un número válido")
        if cant <= 0:
            raise RangoInvalidoError(f"{nombre_campo} debe ser mayor a cero")
        return cant

    #####################################################################################################################



class ReporteService:
    GRUPOS = {                     # Nombre en la base -> nombre que se muestra en el gráfico
        "ALIMENTOS": "Alimentos",
        "BEBIDAS": "Bebidas",
        "LACTEOS": "Lacteos",
        "CARNES Y FIAMBRES": "Carnes y Fiambres",
        "FRUTAS Y VERDURAS": "Frutas y Verduras",
        "PANADERÍA": "Panadería",
        "CONGELADO": "Congelado",
        "LIMPIEZA E HIGIENE": "Limpieza e Higiene",
    }

    def __init__(self, repo_reportes):
        self.repo_reportes = repo_reportes

    def valid_fecha(self,fecha1,fecha2): 
        try:     # Valida el formato de ambas fechas.
            fecha1 = datetime.strptime(fecha1, "%Y-%m-%d").date()
        except ValueError:
            raise FechaInvalidaError("La fecha 1 es inválida. Use AAAA-MM-DD")

        try:
            fecha2 = datetime.strptime(fecha2, "%Y-%m-%d").date()
        except ValueError:
            raise FechaInvalidaError("La fecha 2 es inválida. Use AAAA-MM-DD")

        fecha_min = date(2026, 1, 1)
        fecha_max = date.today()

        for fecha in (fecha1, fecha2):
            if not (fecha_min <= fecha <= fecha_max):
                raise FechaInvalidaError(
                    "Las fechas deben estar entre 2026-01-01 y la fecha de hoy."
                )

        if fecha1 > fecha2:  # Ordena las fechas si fueron ingresadas en orden inverso.
            fecha1, fecha2 = fecha2, fecha1

        return [fecha1, fecha2]

    def ventas_por_grupo(self,fecha1,fecha2):
        fecha1, fecha2 = self.valid_fecha(fecha1, fecha2)
        vendidos = self.repo_reportes.cantidad_por_grupo(fecha1, fecha2)
        # Incluye todos los grupos, con 0 si no tuvieron ventas
        return {nombre: vendidos.get(grupo, 0) for grupo, nombre in self.GRUPOS.items()}
    

    
    def top5_productos(self,fecha1,fecha2):
        fecha1, fecha2 = self.valid_fecha(fecha1, fecha2)
        return self.repo_reportes.top_productos(fecha1, fecha2, 5)
    

#####################################################################################################################

class RecomendacionesService:
    def __init__(self, repo_reportes, repo_productos):
        self.repo_reportes=repo_reportes
        self.repo_productos=repo_productos
        self.producto_riesgo=[]
        self.lacteos_riesgo=[]
        self.items_vendidos_ult_mes={}

    def productos_stock_bajo(self):
        self.producto_riesgo = []  # Se vacía para no repetir productos al volver a abrir la ventana
        self.items_vendidos_ult_mes = self.repo_reportes.cantidades_vendidas_ultimos_dias(30)

        productos = self.repo_productos.listar()  # Una sola consulta, se reutiliza abajo

        # Productos cuyo stock es menor al 25% de lo vendido en el último mes
        producto_riesgo_stock_porcentaje = {}
        for p in productos:
            vendido = self.items_vendidos_ult_mes.get(p.codigo)
            if vendido and p.stock < vendido * 0.25:
                producto_riesgo_stock_porcentaje[p.codigo] = math.ceil(vendido * 0.25 - p.stock)

        for p in productos:
            if p.stock < 6 and p.codigo in producto_riesgo_stock_porcentaje:
                self.producto_riesgo.append((p.codigo,p.nombre,p.marca,p.grupo,p.tipo,p.precio,p.stock,"SI",producto_riesgo_stock_porcentaje[p.codigo]))
            elif p.stock < 6:
                self.producto_riesgo.append((p.codigo,p.nombre,p.marca,p.grupo,p.tipo,p.precio,p.stock,"SI",0))
            elif p.codigo in producto_riesgo_stock_porcentaje:
                self.producto_riesgo.append((p.codigo,p.nombre,p.marca,p.grupo,p.tipo,p.precio,p.stock,"NO",producto_riesgo_stock_porcentaje[p.codigo]))

        return self.producto_riesgo
    

    def lacteos_riesgo_vencimiento(self):
        self.lacteos_riesgo = []  # Se vacía para no repetir
        for p in self.repo_productos.listar():  # Lácteo sin ventas en el último mes = riesgo
            if p.grupo == "LACTEOS" and p.codigo not in self.items_vendidos_ult_mes:
                self.lacteos_riesgo.append((p.codigo,p.nombre,p.marca,p.grupo,p.tipo,p.precio,p.stock))
        return self.lacteos_riesgo

    

    def recom_segun_fechas(self):
        """
        Devuelve un dict con las fechas celebrativas/feriados cuya ventana
        de 7 días previos está activa hoy.

        Retorna: { "Nombre de la fecha": ["recomendación 1", "recomendación 2", ...] }
        """
        hoy = date.today()
        año = hoy.year

        # ── Fechas fijas (día, mes) ──────────────────────────────────────────
        fechas_fijas = {
            "Año Nuevo": {
                "fecha": date(año, 1, 1),
                "recomendaciones": [
                    "Abastecete de bebidas con gas, vinos y espumantes para el brindis.",
                    "Poné en góndola snacks y  picadas veganas para la previa."
                ]
            },
            "Carnaval": {
                "fecha": date(año, 2, 16),  # 2026: lunes 16 feb
                "recomendaciones": [
                    "Fin de semana largo: máxima rotación de bebidas frías y cervezas.",
                    "Stockeate de carbón, sal gruesa y condimentos para asados veganos.",
                    "Ofrecé combos de snacks para reuniones y picadas.",
                ]
            },
            "Día de la Memoria": {
                "fecha": date(año, 3, 24),
                "recomendaciones": [
                    "Feriado inamovible: planificá si abrís o cerrás con anticipación.",
                    "Si abrís, aprovechá la demanda de último momento.",
                ]
            },
            "Malvinas": {
                "fecha": date(año, 4, 2),
                "recomendaciones": [
                    "Posible fin de semana largo con Viernes Santo: doblá el stock de bebidas.",
                    "Alta demanda de productos para asado vegano.",
                ]
            },
            "Semana Santa / Viernes Santo": {
                "fecha": date(año, 4, 3),  # 2026: viernes 3 abr
                "recomendaciones": [
                    "Semana clave: vendés mucha aceitunas y conservas.",
                    "Ofertá harina, levadura y aceite para quienes hacen pan o pizza en casa.",
                    "Huevos de Pascua y chocolates: pedí stock con 2 semanas de anticipación.",
                    "Armá una góndola temática de Semana Santa bien visible.",
                ]
            },
            "Día del Trabajador": {
                "fecha": date(año, 5, 1),
                "recomendaciones": [
                    "Feriado con asado vegano clásico: carbón, sal, chimichurri, condimentos.",
                    "Bebidas: gaseosas, cervezas y vinos son los más pedidos.",
                ]
            },
            "Revolución de Mayo": {
                "fecha": date(año, 5, 25),
                "recomendaciones": [
                    "Feriado patrio con tradición de locro",
                    "Bebidas frías y cervezas rotan mucho en este feriado.",
                    "Considerá extender el horario el día anterior para la demanda de último momento.",
                ]
            },
            "Día de la Bandera": {
                "fecha": date(año, 6, 20),
                "recomendaciones": [
                    "Feriado de invierno: bebidas calientes, yerba y mate cobran protagonismo.",
                    "Vendés bien sopas instantáneas, caldos y fideos para el frío.",
                    "Si es fin de semana largo, sumá snacks y bebidas para reuniones.",
                ]
            },
            "Día de la Independencia": {
                "fecha": date(año, 7, 9),
                "recomendaciones": [
                    "Feriado con posible puente el 10: fin de semana largo de 4 días.",
                    "Pico de ventas en snacks, bebidas y productos de almacén básicos.",
                    "Vacaciones de invierno: cereales, galletitas y lácteos se venden más.",
                ]
            },
            "Vacaciones de Invierno": {
                "fecha": date(año, 7, 13),  # aprox. 3ra semana de julio
                "recomendaciones": [
                    "Chicos en casa: subís ventas de cereales, galletitas, jugos y snacks.",
                    "Chocolates en barra y leche chocolatada son los más pedidos.",
                    "Armá una góndola infantil visible con los productos más buscados.",
                ]
            },
            "San Martín": {
                "fecha": date(año, 8, 17),
                "recomendaciones": [
                    "Feriado trasladable: verificá la fecha oficial del año en curso.",
                    "Fin de semana largo: bebidas, snacks y productos de almacén básicos.",
                ]
            },
            "Día del Estudiante / Primavera": {
                "fecha": date(año, 9, 21),
                "recomendaciones": [
                    "Alta demanda de jóvenes: snacks, bebidas energizantes y cervezas.",
                    "Ideal para ofrecer combos de picada o productos para la previa.",
                    "Si abrís, esperá picos de venta a la tarde.",
                ]
            },
            "Día de la Madre": {
                "fecha": date(año, 10, 18),  # 3er domingo de octubre 2026
                "recomendaciones": [
                    "Armá combos de regalo: vino + chocolates.",
                    "Sidras, espumantes y bombones son los más regalados.",
                    "Decorá la góndola con carteles alusivos.",
                    "Ofrecé bolsitas o packaging bonito para regalos.",
                ]
            },
            "Diversidad Cultural": {
                "fecha": date(año, 10, 12),
                "recomendaciones": [
                    "Feriado: posible fin de semana largo.",
                    "Aprovechá para ofrecer promos de productos de almacén.",
                ]
            },
            "CyberMonday": {
                "fecha": date(año, 10, 26),  # aprox. último lunes de octubre
                "recomendaciones": [
                    "Aunque no vendas online, sumáte con descuentos propios ese lunes.",
                    "La gente busca ofertas: ofrecé 2x1 o precio especial en productos clave.",
                ]
            },
            "Navidad": {
                "fecha": date(año, 12, 25),
                "recomendaciones": [
                    "Máximo pico del año: pedí el triple de sidra, espumante y pan dulce.",
                    "Turrones, budines y garrapiñadas",
                    "Extendé el horario el 24 a la tarde: es cuando más se vende.",
                ]
            },
            "Nochevieja": {
                "fecha": date(año, 12, 31),
                "recomendaciones": [
                    "Segunda fecha más importante del año: bebidas, picada y snacks.",
                    "Sidras, espumantes y cervezas se agotan rápido: pedí con anticipación.",
                    "Ofrecé combos de picada o canastas para festejos.",
                    "Extendé el horario si podés: la demanda pico es el 31 a la tarde.",
                ]
            },
        }

        DIAS_ANTICIPACION = 7
        resultado = {}

        for nombre, info in fechas_fijas.items():
            fecha = info["fecha"]
            inicio_ventana = fecha - timedelta(days=DIAS_ANTICIPACION)
            if inicio_ventana <= hoy <= fecha:
                resultado[nombre] = info["recomendaciones"]

        return resultado


        

    
        







        