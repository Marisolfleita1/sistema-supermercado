import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import mplcursors

from tkinter import messagebox
from exceptions import *


class Ui_kpis(tk.Toplevel):

	BG_MAIN    = "#f0f7f0"
	BG_CARD    = "#ffffff"
	GREEN_DARK = "#2e7d32"
	GREEN_MID  = "#4caf50"
	GREEN_LITE = "#c8e6c9"
	TXT_DARK   = "#1b5e20"
	TXT_GRAY   = "#546e7a"
	RED_SALIR  = "#d47f7f"

	def __init__(self, parent, dict_kpis, handlers):
		super().__init__(parent)
		self.menu = parent
		self.title("KPIs")
		self.dict_kpi1,self.list_kpi2 = dict_kpis
		self.handlers = handlers
		self.cursor = None

		self.configure(bg=self.BG_MAIN)
		try:
			self.state("zoomed")
		except tk.TclError:
			w = self.winfo_screenwidth()
			h = self.winfo_screenheight()
			self.geometry(f"{w}x{h}+0+0")

		self.minsize(320,400)

		self.lbl_titulo = tk.Label(
			self, text="KPIs del negocio",
			font=("Segoe UI",20,"bold"),
			bg=self.BG_MAIN,
			fg=self.GREEN_DARK
		)
		self.lbl_titulo.pack(pady=(10,5))

# ------------------- Frame de fechas -------------------
		self.frm = tk.Frame(
			self,
			bg=self.BG_CARD,
			highlightbackground=self.GREEN_LITE,
			highlightthickness=1,
			padx=10,
			pady=8
		)
		self.frm.pack(pady=5)

		self.var_fecha1 = tk.StringVar()
		self.var_fecha2 = tk.StringVar()

		tk.Label(self.frm,text="Fecha Inicial",bg=self.BG_CARD,fg=self.TXT_DARK).grid(row=0,column=0,padx=5)
		self.entry_fecha1 = tk.Entry(self.frm,textvariable=self.var_fecha1,width=12)
		self.entry_fecha1.grid(row=0,column=1,padx=5)
		self.entry_fecha1.bind("<KeyPress>",self.validar_fecha)

		tk.Label(self.frm,text="Fecha Final",bg=self.BG_CARD,fg=self.TXT_DARK).grid(row=0,column=2,padx=5)
		self.entry_fecha2 = tk.Entry(self.frm,textvariable=self.var_fecha2,width=12)
		self.entry_fecha2.grid(row=0,column=3,padx=5)
		self.entry_fecha2.bind("<KeyPress>",self.validar_fecha)

		self.btn_actualizar = tk.Button(
			self.frm,text="Actualizar",
			command=self._on_click_actualizar,
			bg=self.GREEN_MID,fg="white",
			relief="flat"
		)
		self.btn_actualizar.grid(row=0,column=4,padx=10)

# ------------------- Frame principal -------------------
		self.main_frame = tk.Frame(self,bg=self.BG_MAIN)
		self.main_frame.pack(fill="both",expand=True)

		# ------------------- Gráficos -------------------
		self.fig,self.ax = plt.subplots(1,2,figsize=(11,5))
		self.fig.patch.set_facecolor(self.BG_MAIN)#color a figura completa
		plt.subplots_adjust(bottom=0.25)

		self.graficos_frame = tk.Frame(self.main_frame,bg=self.BG_MAIN)
		self.graficos_frame.pack(pady=5)
		
		# Insertar gráfico en Tkinter
		self.mpl_canvas = FigureCanvasTkAgg(self.fig,master=self.graficos_frame)
		self.mpl_canvas.get_tk_widget().pack()

		# Dibujar con los datos iniciales
		self._redibujar()

# ------------------- Botones inferiores -------------------
		self.botones_frame = tk.Frame(self.main_frame,bg=self.BG_MAIN)
		self.botones_frame.pack(pady=5)

		self.btn_recomendaciones = tk.Button(
			self.botones_frame,
			text="Recomendaciones",
			command=self.handlers['on_recomendaciones'],
			bg=self.GREEN_MID,
			fg="white",
			relief="flat"
		)
		self.btn_recomendaciones.pack(side="left",padx=8)

		self.btn_salir = tk.Button(
			self.botones_frame,
			text="Salir",
			command=self.destroy,
			bg=self.RED_SALIR,
			fg="white",
			relief="flat"
		)
		self.btn_salir.pack(side="left",padx=8)

	# Se llama por actualizar al cambiar fechas
	def _redibujar(self):
		# destruir cursor viejo antes de limpiar
		if self.cursor is not None:
			self.cursor.remove()
			self.cursor = None

		self.ax[0].cla()# Limpia el contenido de ambos gráficos antes de volver a dibujarlos
		self.ax[1].cla()

		nombres_grupo = []
		totales = []
		productos = []
		ingresos = []

		for nombre, total in self.dict_kpi1.items():
			nombres_grupo.append(nombre)
			totales.append(total)

		for producto, ingreso, codigo, marca, grupo, tipo in self.list_kpi2:
			productos.append(producto)
			ingresos.append(ingreso)

		# Barras con la paleta de colores de la app
		self.ax[0].bar(nombres_grupo, totales, color=self.GREEN_MID)
		self.ax[0].set_title("Unidades vendidas por Grupo", color=self.TXT_DARK)
		self.ax[0].set_ylabel("Cantidad vendida (unidades)", color=self.TXT_DARK)
		self.ax[0].tick_params(axis="x", rotation=45) # Configura la rotación y color de las etiquetas de los eje
		self.ax[0].set_facecolor(self.BG_CARD)

		barras = self.ax[1].bar(productos, ingresos, color=self.GREEN_DARK)
		self.ax[1].set_title("Top 5 Productos por ingresos", color=self.TXT_DARK)
		self.ax[1].set_ylabel("Ingresos ($)", color=self.TXT_DARK)
		self.ax[1].tick_params(axis="x", rotation=45)
		self.ax[1].set_facecolor(self.BG_CARD)

		self.cursor = mplcursors.cursor(barras, hover=True, multiple=False)  # # Crea un cursor interactivo

		@self.cursor.connect("add")# Define una función que se ejecuta cuando el usuario pasa el cursor sobre una barra
		def mostrar_info(sel):
			i = sel.index
			p = self.list_kpi2[i]
			sel.annotation.set_text(
				f"Producto: {p[0]}\nCódigo: {p[2]}\n"
				f"Marca: {p[3]}\nGrupo: {p[4]}\nTipo: {p[5]}"
			)

		self.fig.tight_layout() # Ajusta automáticamente los elementos de la figura para evitar superposiciones
		self.mpl_canvas.draw() # Actualiza el gráfico mostrado en la interfaz Tkinter

	# Actualiza el grafico tomando las nuevas fechas, pasandole a una funcion de actualizar en la app
	# que devuelve nuevo diccionario y lista. Con eso nuevo se redibuja el grafico llamando a redibujar
	def _on_click_actualizar(self):
		try:
			fecha1 = self.var_fecha1.get() # Obtiene las fechas ingresadas por el usuario.
			fecha2 = self.var_fecha2.get()
		
			self.dict_kpi1, self.list_kpi2= self.handlers['on_actualizar'](fecha1,fecha2)
			self._redibujar()
		except CampoVacioError as e:
			messagebox.showerror('Campo incompleto', str(e))
		except FechaInvalidaError as e:
			messagebox.showerror('Fecha inválida', str(e))
		except Exception as e:
			messagebox.showerror('Error inesperado', str(e))

	# Valida que el usuario vaya ingresando en formato ISO la fecha (esto es solo feedback visual,
	# se podría prescindir), no le deja ingresar otra cosa que no sean numeros y le da la cantidad a ingresar
	def validar_fecha(self, event):
		entry = event.widget ## Obtiene el campo Entry donde ocurrió el evento de teclado
		tecla = event.char # Obtiene el carácter ingresado por el usuario

		teclas_permitidas = ["BackSpace", "Delete", "Left", "Right"]

		if event.keysym in teclas_permitidas: # Si la tecla presionada es una de las permitidas, no aplica la validación
			return

		if not tecla.isdigit(): # Verifica que el carácter ingresado sea un número
			return "break" # detiene el evento de teclado y evita que el carácter inválido se escriba en el Entry

		texto = entry.get().replace("-", "") # Obtiene el contenido actual del Entry eliminando los guiones

		if len(texto) >= 8:
			return "break"

		texto += tecla # Agrega el nuevo dígito ingresado al texto existente
		nuevo = ""

		for i, c in enumerate(texto):
			if i == 4 or i == 6:
				nuevo += "-"
			nuevo += c

		entry.delete(0, tk.END) #tk.END indica hasta el último carácter.
		entry.insert(0, nuevo)

		return "break" # Evita que Tkinter vuelva a insertar la tecla presionada 

	
