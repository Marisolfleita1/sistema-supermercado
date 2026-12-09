from model import *

from ui_login import *
from ui_menu import *
from ui_stock import *
from ui_ventas import *
from ui_Kpis import *
from ui_recomendaciones import *

from repository_mysql import RepoUsuariosMySQL
from repository_mysql import RepoProductosMySQL
from repository_mysql import RepoFacturasMySQL
from repository_mysql import RepoReportesMySQL
from repository_mysql import RepoRolesMySQL

from services import *

import winsound #Biblioteca de windows

from datetime import date,timedelta

from exceptions import *

class App:
    def __init__(self,root):
        self.root=root

        self.RepoProductos=RepoProductosMySQL()      
        self.RepoUsuarios = RepoUsuariosMySQL()
        self.RepoFacturas = RepoFacturasMySQL()
        self.RepoReportes = RepoReportesMySQL()
        self.RepoRoles = RepoRolesMySQL()

        self.AuthService=AuthService(self.RepoUsuarios,self.RepoRoles) #Instancia clase authservice para manejo de usuario y demás a usar
        self.VentasService=VentasService(self.RepoProductos,self.RepoFacturas)
        self.ABMService=ABMservice(self.RepoProductos)
        self.ReporteService=ReporteService(self.RepoReportes)
        self.RecomendacionesService=RecomendacionesService(self.RepoReportes,self.RepoProductos)

        self.ingresar=self.ingreso # Guarda una referencia al método que se ejecutará al apretar el btn de iniciar sesión
        self.ui_login=ui_login(self.root,self.ingresar) # Instancia la clase que representa la ventana de inicio de sesión

        self.menu=None    # Inicialización de las distintas interfaces de la aplicación.
        self.stock=None   # Se crean como None porque todavía no han sido instanciadas.
        self.ventas=None
        self.kpis=None
        self.recomendaciones=None

        
        self.handlers_stock={'on_agregar': self.alta,    # Diccionario de callbacks para la ventana de gestión de stock (ABM)
                        'on_modificar': self.guardar_edicion
                        }
        self.handlers_ventas={'on_agregar_item':self.agregar_item, # Diccionario de callbacks para la ventana de ventas
                              'on_eliminar_item':self.eliminar_item,
                              'on_emitir_factura':self.emitir_factura
                            }
        
        self.handlers_menu={'on_activar_ventas':self.activar_ventas, # Diccionario de callbacks para el menú principal
                              'on_activar_abm':self.activar_abm, 
                              'on_activar_kpis':self.activar_kpis
                            }
        self.handlers_kpis={'on_actualizar':self.actualizar_kpis, # Diccionario de callbacks para la ventana de KPIs
                            'on_recomendaciones':self.activar_recomendaciones
                           }

    def _ventana_activa(self):
    #Retorna la ventana hija abierta, o None si no hay ninguna
        for v in [self.stock, self.ventas, self.kpis]:
            if v is not None and v.winfo_exists():      #Como winfo_exists() devuelve False cunado se sale de la ventana ya sea con boton salir o con X
                return v
        return None

    def activar_abm(self):
        activa=self._ventana_activa() # Verifica que no exista otra ventana hija abierta(padre menu,hijas: abm,ventas y kpis)
        if activa:
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)  #sonido de advertencia
            activa.focus_force()# la trae al frente
            return  #Finaliza el método
        self.stock=Ui_stock(self.menu,self.handlers_stock,self.RepoProductos.listar()) #Si no hay otra abierta instancia abm

        
    def activar_ventas(self):
        activa = self._ventana_activa() # Verifica que no exista otra ventana hija abierta(padre menu,hijas: abm,ventas y kpis)
        if activa:
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)  #sonido de advertencia
            activa.focus_force()  # la trae al frente
            return
        self.ventas = Ui_ventas(self.menu, self.handlers_ventas)


    def activar_kpis(self):
        activa= self._ventana_activa()# Verifica que no exista otra ventana hija abierta(padre menu,hijas: abm,ventas y kpis)
        if activa:
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)  #sonido de advertencia
            activa.focus_force()  
            return
        self.kpis=Ui_kpis(self.menu,self.dict_kpis(),self.handlers_kpis)


    def activar_recomendaciones(self):
        if not self.recomendaciones or not self.recomendaciones.winfo_exists():  # Si la ventana de recomendaciones no existe, la instancia.
            self.recomendaciones= Ui_recomendaciones(self.kpis,self.riesgos_y_recomendaciones())
        else:
            self.recomendaciones.focus_force()  # En caso contrario, la trae al frente

    def ingreso(self,usuario,password):
        acceso=self.AuthService.login(usuario,password)  # Valida las credenciales mediante el metodo de authservice.
        if acceso :
            puede=self.AuthService.puede() # obtiene los permisos asociados al rol del usuario.
            Venta,ABM,KPIs=puede
            if not self.menu or not self.menu.winfo_exists():
                self.root.withdraw()  # ← oculta el login
                self.menu=ui_menu(self.root,Venta,ABM,KPIs,self.handlers_menu,usuario)# instancia menú
            else:
                self.menu.focus_force()
        else:
            raise UsuarioNoEncontradoError("Usuario o contraseña incorrectos")
        

    def salir(self,ventana):   #para que todas las ventanas usen en su boton de salir
        ventana.destroy()     #winfo_exists() pasa devolver  False cuando se jecuta este destroy


############################################################################################
   
    def alta(self,nombre,marca,grupo,tipo,str_precio,str_stock):
        detalles_prod=self.ABMService.alta(nombre,marca,grupo,tipo,str_precio,str_stock)
        tag = "activo" if detalles_prod[0][6]>0 else "inactivo"
        detalles_prod.append(tag)
        return detalles_prod
    
    

    def guardar_edicion(self,codigo,nombre,marca,grupo,tipo,precio,stock):        
        lista_detalles=self.ABMService.guardar_edicion(codigo,nombre,marca,grupo,tipo,precio,stock)
        tag = "activo" if lista_detalles[0][6]>0 else "inactivo"
        lista_detalles.append(tag)
        return lista_detalles
        
############################################################################################################

    def agregar_item(self,codigo,cantidad):
        detalle_producto=self.VentasService.agregar_items(codigo,cantidad)     # Agrega el producto a la venta mediante VentasService.
        detalle_prod=[self.VentasService.total,(detalle_producto['codigo'],detalle_producto['nombre'],detalle_producto['marca'],detalle_producto['grupo'],detalle_producto['tipo'],detalle_producto['precio unitario'],detalle_producto['cantidad'],detalle_producto['sub total'])]
        return detalle_prod

    def eliminar_item(self,codigo,cant):
        self.VentasService.eliminar_item(codigo,cant) #elimina seleccion de la lista de items
        return self.VentasService.total
    
    def emitir_factura(self):
        usuario=self.AuthService.usuario_actual 
        usuario_nombre=usuario.username
        self.VentasService.emitir_factura(usuario_nombre)     # Registra la venta utilizando el usuario autenticado.
        return usuario_nombre #para crear el ticket visuañ en ña ventana 

#########################################################################################################

    def actualizar_kpis(self,fecha1,fecha2):
        if not fecha1 or not fecha2:
            raise CampoVacioError("Debe ingresar ambas fechas")
        # Consulta y devuelve los indicadores actualizados.
        nuevo_dict = self.ReporteService.ventas_por_grupo(fecha1, fecha2)
        nueva_lista = self.ReporteService.top5_productos(fecha1, fecha2)

        return nuevo_dict, nueva_lista

    def dict_kpis(self): # Obtiene las ventas por grupo correspondientes al último año.# Obtiene el ranking de los cinco productos más vendidos del último año.
        fecha2 = datetime.now().date() 
        fecha1 = date(2026, 1, 1)
        fecha1 = fecha1.strftime("%Y-%m-%d")
        fecha2 = fecha2.strftime("%Y-%m-%d")
        return self.ReporteService.ventas_por_grupo(fecha1,fecha2),self.ReporteService.top5_productos(fecha1,fecha2)
    
    ################################################################################################################################################
    #RECOMENDACIONES

    def riesgos_y_recomendaciones(self): # Obtiene los indicadores de riesgo y las recomendaciones para la gestión del stock.
        return (
            self.RecomendacionesService.productos_stock_bajo(),
            self.RecomendacionesService.lacteos_riesgo_vencimiento(),
            self.RecomendacionesService.recom_segun_fechas()
            ) 