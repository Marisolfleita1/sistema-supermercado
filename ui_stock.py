
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from exceptions import *


class Ui_stock(tk.Toplevel):
    def __init__(self, parent, handlers, lista_objet_productos):
        super().__init__(parent)
        self.menu = parent
        self.title("Stock")
        self.handlers = handlers
        self.lista_obj_productos = lista_objet_productos


        # Misma paleta de colores
        BG_MAIN    = "#f0f7f0"
        BG_CARD    = "#ffffff"
        GREEN_DARK = "#2e7d32"
        GREEN_MID  = "#4caf50"
        GREEN_LITE = "#c8e6c9"
        TXT_DARK   = "#1b5e20"
        TXT_GRAY   = "#546e7a"

        # -------------------------------------------------------------
        self.configure(bg=BG_MAIN)
        try:
            self.state("zoomed")
        except tk.TclError:
            ancho = self.winfo_screenwidth()
            alto = self.winfo_screenheight()
            self.geometry(f"{ancho}x{alto}+0+0")
       
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Card.TFrame", background=BG_CARD)
        style.configure("Card.TLabel", background=BG_CARD, foreground=TXT_DARK,font=("Segoe UI", 9, "bold"))
        style.configure("Stock.Treeview.Heading",background=GREEN_DARK,foreground="white",font=("Segoe UI", 9, "bold"),relief="flat")
        style.map("Stock.Treeview.Heading",background=[("active", GREEN_MID)]) #tipo hover

        # Cuerpo del treeview (no afecta los tags de fila, que se aplican encima)
        style.configure("Stock.Treeview",background=BG_CARD,fieldbackground=BG_CARD,foreground=TXT_GRAY,rowheight=24)
        style.map("Stock.Treeview",background=[("selected", GREEN_DARK)],foreground=[("selected", "white")])

        style.configure("Stock.TEntry",fieldbackground="white",foreground=TXT_DARK,bordercolor=GREEN_MID,lightcolor=GREEN_LITE,darkcolor=GREEN_LITE,padding=3)
        style.map("Stock.TEntry",bordercolor=[("focus", GREEN_DARK)])

        # --- Combobox (grupo) ---
        style.configure("Stock.TCombobox",fieldbackground="white",background=GREEN_LITE,foreground=TXT_DARK,arrowcolor=GREEN_DARK,padding=3)
        style.map("Stock.TCombobox",fieldbackground=[("readonly", "white")],foreground=[("readonly", TXT_DARK)])

        style.configure("Stock.TButton",background=GREEN_MID,foreground="white",font=("Segoe UI", 9, "bold"),padding=(12, 6),relief="flat")
        style.map("Stock.TButton",background=[("active", GREEN_DARK), ("pressed", GREEN_DARK)],foreground=[("disabled", TXT_GRAY)])

        
        cols = ("codigo", "nombre", "marca", "grupo", "tipo", "precio", "stock", "activo")
        # Frame contenedor del treeview y su scrollbar
        self.tv_frame = tk.Frame(self, bg=BG_MAIN)
        self.tv_frame.pack(fill="both", expand=True, padx=10, pady=(10, 6))

        self.tv = ttk.Treeview(self.tv_frame, columns=cols, show="headings", height=8, style="Stock.Treeview")
        for c in cols:
            self.tv.heading(c, text=c.capitalize())
            self.tv.column(c, width=120, anchor=tk.CENTER)

        # Scrollbar vertical
        self.scrollbar = ttk.Scrollbar(self.tv_frame, orient="vertical", command=self.tv.yview)
        # conecta el Treeview con la Scrollbar
        self.tv.configure(yscrollcommand=self.scrollbar.set)

        self.tv.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Colores de cada producto según activo o no.
        self.tv.tag_configure("activo", background=GREEN_LITE, foreground=TXT_DARK)
        self.tv.tag_configure("inactivo", background="#ef9a9a", foreground="#7f1d1d")

        for p in self.lista_obj_productos:
            estado = p.activo  # True / False
            tag = "activo" if estado else "inactivo"
            texto_estado = "Activo" if estado else "Inactivo"
            self.tv.insert("", tk.END,
                            values=(p.codigo, p.nombre, p.marca, p.grupo, p.tipo, p.precio, p.stock, texto_estado),
                            tags=(tag,))

        # -------------------------------------------------------------
        # Frame contenedor del formulario
        self.frm = ttk.Frame(self, style="Card.TFrame", padding=12)
        self.frm.pack(pady=6, padx=10, fill="x")

        self.var_nombre = tk.StringVar()
        self.var_marca = tk.StringVar()
        self.var_grupo = tk.StringVar()
        self.var_tipo = tk.StringVar()
        self.var_precio = tk.StringVar()  
        self.var_stock = tk.StringVar()

        # Entry del código: no debe poder ser modificado por el usuario,
        # se usa solo para mostrar el código cuando selecciona una fila
        self.var_codigo = tk.StringVar()
        label_codigo = ttk.Label(self.frm, text="Codigo", style="Card.TLabel")
        label_codigo.grid(row=0, column=0, padx=4, pady=4, sticky="w")
        entry_codigo = ttk.Entry(self.frm, textvariable=self.var_codigo, state="readonly", #solo lectura
                                  style="Stock.TEntry")
        entry_codigo.grid(row=0, column=1, padx=4, pady=4)

        # Validaciones
        vcmd_precio = (self.register(lambda n: n == "" or n.replace(".", "", 1).isdigit()), "%P")
        vcmd_stock = (self.register(lambda n: n == "" or n.isdigit()), "%P")

        # Widgets
        self.widgets = {}

        for i, (lbl, var, w) in enumerate((
                ("nombre", self.var_nombre, 20),
                ("marca", self.var_marca, 20),
                ("grupo", self.var_grupo, 10),
                ("tipo", self.var_tipo, 10),
                ("precio", self.var_precio, 10),
                ("stock", self.var_stock, 10)
        )):

            col = 2 * (i + 1)

            ttk.Label(self.frm, text=lbl, style="Card.TLabel").grid(row=0, column=col, padx=4, sticky="w")

            if lbl == "grupo":
                widget = ttk.Combobox(
                    self.frm,
                    textvariable=var,
                    values=[
                        "Alimentos",
                        "Bebidas",
                        "Lacteos",
                        "Carnes y Fiambres",
                        "Frutas y Verduras",
                        "Panadería",
                        "Congelado",
                        "Limpieza e Higiene"
                    ],
                    state="readonly",
                    width=w,
                    style="Stock.TCombobox"
                )

            elif lbl == "precio":
                widget = ttk.Entry(
                    self.frm,
                    textvariable=var,
                    width=w,
                    validate="key",
                    validatecommand=vcmd_precio,
                    style="Stock.TEntry"
                )
            elif lbl == "stock":
                widget = ttk.Entry(
                    self.frm,
                    textvariable=var,
                    width=w,
                    validate="key",
                    validatecommand=vcmd_stock,
                    style="Stock.TEntry"
                )
            else:
                widget = ttk.Entry(self.frm, textvariable=var, width=w, style="Stock.TEntry")

            widget.grid(row=0, column=col + 1, padx=4)
            self.widgets[lbl] = widget

        # Entry de "activo": no lo modifica el usuario
        self.var_activo = tk.StringVar()
        label_activo = ttk.Label(self.frm, text="Esta", style="Card.TLabel")
        label_activo.grid(row=0, column=14, padx=4, pady=4, sticky="w")
        entry_activo = ttk.Entry(self.frm, textvariable=self.var_activo, state="readonly",
                                  style="Stock.TEntry")
        entry_activo.grid(row=0, column=15, padx=4, pady=4)

        
    
        # ------------------------ Fila de botones-------------------------------------
        botones_frame = ttk.Frame(self.frm, style="Card.TFrame")
        botones_frame.grid(row=1, column=0, columnspan=16, pady=(14, 4))

        ttk.Button(botones_frame, text="Agregar", command=self.on_agregar,
                   style="Stock.TButton").grid(row=0, column=0, padx=8)

        ttk.Button(botones_frame, text="Guardar cambios", command=self.on_modificar,
                   style="Stock.TButton").grid(row=0, column=1, padx=8)

        ttk.Button(botones_frame, text="Salir", command=self.destroy,
                   style="Stock.TButton").grid(row=0, column=2, padx=8)

        # Selección de fila del treeview -> dispara el handler de edición
        self.tv.bind("<<TreeviewSelect>>", self.cargar_para_editar)

# event → pasado por el bind(osea al hacer click por eso predertminamos con none)
    def cargar_para_editar(self,event=None):
        # Obtiene el producto seleccionado en el Treeview.
        sel=self.tv.selection()
        if not sel: return
        # Carga los datos del producto en el formulario.
        vals=self.tv.item(sel[0],'values')
        self.var_codigo.set(vals[0])
        self.var_nombre.set(vals[1])
        self.var_marca.set(vals[2])
        self.var_grupo.set(vals[3])
        self.var_tipo.set(vals[4])
        self.var_precio.set(float(vals[5]))
        self.var_stock.set(int(vals[6]))
        self.var_activo.set(vals[7])

        # Bloquea la edición de los datos identificatorios del producto.
        self.widgets["nombre"].config(state="readonly") #readonly: el usuario puede seleccionar y copiar el texto, pero no modificarlo.
        self.widgets["marca"].config(state="readonly")
        self.widgets["tipo"].config(state="readonly")

        self.widgets["grupo"].config(state="disabled")#disabled: el widget queda completamente deshabilitado, incluso suele verse gris y no permite interact

    def on_agregar(self):
        try:
            nombre=self.var_nombre.get().upper()  # Obtiene los datos ingresados en el formulario.
            marca=self.var_marca.get().upper()
            grupo=self.var_grupo.get().upper()
            tipo=self.var_tipo.get().upper()
            str_precio=self.var_precio.get()
            str_stock=self.var_stock.get()

            detalles_prod=self.handlers['on_agregar'](nombre,marca,grupo,tipo,str_precio,str_stock)
            self.tv.insert("", tk.END,values=detalles_prod[0],tags=(detalles_prod[1],))
            # Restablece los campos del formulario.
            self.var_nombre.set("")
            self.var_marca.set("")
            self.var_grupo.set("")
            self.var_tipo.set("")
            self.var_precio.set(0.0)
            self.var_stock.set(0)
        except CampoVacioError as e:
            messagebox.showerror('Campos vacíos', str(e))
        except ProductoRepetidoError as e:
            messagebox.showerror('El producto ya está en el stock', str(e))
        except Exception as e:
            messagebox.showerror('Error de alta',str(e))


   
    def on_modificar(self):
        try:
            sel=self.tv.selection()  # Obtiene el producto seleccionado para editar.
            if not sel: return #la funcion no hace nada si no hay seleccion  
            valores = self.tv.item(sel[0], 'values') # Obtiene los valores del producto seleccionado en el Treeview.
            stock =self.var_stock.get()
            precio=self.var_precio.get()

            lista_detalles=self.handlers['on_modificar'](valores[0],valores[1],valores[2],valores[3],valores[4],precio,stock)

            # Refresca la información mostrada en el Treeview.
            self.tv.item(sel[0], values=lista_detalles[0],tags=(lista_detalles[1],))
    
            # Limpia el formulario y elimina la selección actual.
            self.var_codigo.set("")
            self.var_nombre.set("")
            self.var_marca.set("")
            self.var_grupo.set("")
            self.var_tipo.set("")
            self.var_precio.set(0.0)
            self.var_stock.set(0)
            self.tv.selection_remove(sel[0])
            
            # Habilita nuevamente los campos bloqueados durante la edición.
            self.widgets["nombre"].config(state="normal")
            self.widgets["marca"].config(state="normal")
            self.widgets["tipo"].config(state="normal")
    
            self.widgets["grupo"].config(state="readonly")
        except CampoVacioError as e:
            messagebox.showerror('Campos vacíos', str(e))
        except TipoDatoError as e:
            messagebox.showerror('Error Tipo de Dato', str(e))
        except Exception as e:
            messagebox.showerror('Error de guardar modificacion',str(e))
