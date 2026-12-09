import tkinter as tk
from tkinter import Toplevel,ttk
from tkinter import messagebox
from exceptions import *

class Ui_ventas(tk.Toplevel):
    def __init__(self,parent,handlers): 
        super().__init__(parent)
        self.menu=parent
        self.title("Ventas")
        self.handlers=handlers

        # ---------------------------------------------------------------
        # Colores (misma paleta que login / KPIs / stock)
        # ---------------------------------------------------------------
        BG_MAIN    = "#f0f7f0"
        GREEN_DARK = "#2e7d32"
        GREEN_MID  = "#4caf50"
        self.configure(bg=BG_MAIN)  # fondo de la ventana

        try:
            self.state("zoomed")
        except tk.TclError:
            self.geometry(f"{self.winfo_screenwidth()}x{self.winfo_screenheight()}+0+0")

        # Estilosss
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview.Heading", background=GREEN_DARK, foreground="white")
        style.configure("TButton", background=GREEN_MID, foreground="white")
        style.map("TButton", background=[("active", GREEN_DARK)])
        style.configure("TFrame", background=BG_MAIN)
        style.configure("TLabel", background=BG_MAIN)

     #Usamos una TUPLA para def columnas del treeview
        cols=("codigo","nombre","marca","grupo","tipo","Precio Unitario","cantidad","Sub_total")
        #creamos treeview
        self.tv=ttk.Treeview(self,columns=cols, show="headings",height=8)
        #Definimos el texto de encabezado cada colo y ancho col
        for c in cols:
            self.tv.heading(c, text=c.capitalize())
            self.tv.column(c,width=120,anchor=tk.CENTER)
        self.tv.pack(fill="both", expand=True)


        self.frm=ttk.Frame(self)
        self.frm.pack(pady=6)

        self.var_codigo=tk.StringVar()
        ttk.Label(self.frm,text="Codigo Producto").grid(row=0, column=0,padx=4)
        ttk.Entry(self.frm,textvariable=self.var_codigo, width=10).grid(row=0,column=1,padx=4)

        self.var_cantidad=tk.StringVar()
        vcmd_cant = (self.register(lambda n: n == "" or n.isdigit()),"%P")
        ttk.Label(self.frm,text="Cantidad").grid(row=0, column=2,padx=4)
        ttk.Entry(self.frm,textvariable=self.var_cantidad, validate="key",validatecommand=vcmd_cant,width=10).grid(row=0,column=3,padx=4)


        self.agregar_item=ttk.Button(self.frm,text="Añadir",command=self.on_agregar_item) #conectado al handler que agrega cosas al treeview
        self.agregar_item.grid(row=0,column=5,padx=4)

        self.eliminar_item=ttk.Button(self.frm,text="Eliminar",command=self.on_eliminar_item) #conectado al handler que elimina cosas al treeview
        self.eliminar_item.grid(row=0,column=6,padx=4)

        self.var_total=tk.DoubleVar()
        self.label_total=tk.Label(self.frm,text="TOTAL: ",bg=BG_MAIN)
        self.label_total.grid(row=0,column=9,padx=4)
        self.total=tk.Label(self.frm, textvariable=self.var_total,bg=BG_MAIN)
        self.total.grid(row=0,column=10,padx=4)

        self.btn_emitir=ttk.Button(self.frm, text="Emitir Venta",command=self.on_emitir_factura) 
        self.btn_emitir.grid(row=2,column=3)
    
        self.btn_salir=ttk.Button(self.frm, text="Salir",command=self.destroy) 
        self.btn_salir.grid(row=3,column=3)


    def on_agregar_item(self):
        try:
            # Obtiene y  los datos ingresados para agregar un producto al carrito.
            codigo=self.var_codigo.get().upper()
            cantidad=self.var_cantidad.get()
            detalle_prod=self.handlers['on_agregar_item'](codigo,cantidad)
            
            self.tv.insert("", tk.END,values=(detalle_prod[1]))
            self.var_total.set(detalle_prod[0])
            self.var_codigo.set("")
            self.var_cantidad.set("")
        except CampoVacioError as e:
            messagebox.showerror('Error al agregar', str(e))
        except TipoDatoError as e:
            messagebox.showerror('Error al agregar', str(e))
        except RangoInvalidoError as e:
            messagebox.showerror('Error al agregar', str(e))
        except StockInsuficienteError as e:
            messagebox.showerror('Stock insuficiente', str(e))
        except ProductoNoEncontradoError as e:
            messagebox.showerror('Producto no encontrado', str(e))
        except Exception as e:
            messagebox.showerror('Error inesperado', str(e))

    def on_eliminar_item(self):
        sel=self.tv.selection()    # Obtiene el producto seleccionado del carrito.
        if not sel: return 
        valores = self.tv.item(sel[0], 'values')   #Devuelve tuplaaa accedemos valoresz[0],valoresz[1] etc
        total=self.handlers['on_eliminar_item'](valores[0],int(valores[6]))
        self.var_total.set(total) #actualiza el total
        self.tv.delete(sel[0])     # Elimina el producto del Treeview.
        

    
    def on_emitir_factura(self):
        confirmado=messagebox.askyesno("Confirmación", "¿Desea conirmar la Compra?")
        if confirmado:
            try:
                usuario_nombre=self.handlers['on_emitir_factura']()
                 ####################### TICKET  ###################################
                # Genera el ticket de compra a partir de los productos del carrito.
                ticket = "=== TICKET ===\n\n"
                total = 0
                for indice_fila in self.tv.get_children():# Recupera los datos de cada producto del Treeview para generar el ticket.
                    valores = self.tv.item(indice_fila, "values")
                    producto = valores[1]
                    cantidad = int(valores[6])
                    subtotal =float(valores[7])
                    total += subtotal
                    ticket += f"{producto} x{cantidad} - ${subtotal}\n"
                ticket += f"\nTOTAL: ${total}\n\n"
                ticket += f"\nCajero/a: {usuario_nombre}"
                ####################### TICKET  ###################################

                self.tv.delete(*self.tv.get_children())   #get_children() obtiene todas las filas del árbol.delete(*...) las elimina todas.El *  sirve para desempaquetar una lista o tupla, es decir, tomar sus elementos y pasarlos uno por uno.
                self.var_total.set(0.0) #reinicia el total 
                messagebox.showinfo('Exito','Compra Exitosa')
                messagebox.showinfo("Ticket de compra", ticket)
            except CarritoVacioError as e:
                messagebox.showerror('Carrito Vacio', str(e))
            except Exception as e:
                messagebox.showerror('Error inesperado', str(e))

