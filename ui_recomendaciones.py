import tkinter as tk
from tkinter import Toplevel, ttk


class Ui_recomendaciones(tk.Toplevel):
	def __init__(self, parent, riesgos_y_recomendaciones):
		super().__init__(parent)
		self.kpis = parent
		self.title("Recomendaciones")

		self.prod_stock_min, self.lacteos_riesgo_vencimiento, self.recom_segun_fechas = riesgos_y_recomendaciones

		# ---------------------------------------------------------------
		# Misma paleta de colores usada en el login y en la ventana de KPIs
		# ---------------------------------------------------------------
		BG_MAIN    = "#f0f7f0"
		BG_CARD    = "#ffffff"
		GREEN_DARK = "#2e7d32"
		GREEN_MID  = "#4caf50"
		GREEN_LITE = "#c8e6c9"
		TXT_DARK   = "#1b5e20"
		TXT_GRAY   = "#546e7a"

		# Fondo general de la ventana
		self.configure(bg=BG_MAIN)

		try:
			self.state("zoomed")
		except tk.TclError:
			w = self.winfo_screenwidth()
			h = self.winfo_screenheight()
			self.geometry(f"{w}x{h}+0+0")

		self.minsize(320, 400)


		style = ttk.Style(self)
		style.theme_use("clam")
		style.configure(
			"Treeview",
			background=BG_CARD,
			fieldbackground=BG_CARD,
			foreground=TXT_DARK,
			rowheight=24,
		)
		style.configure(
			"Treeview.Heading",
			background=GREEN_DARK,
			foreground="white",
			font=("Segoe UI", 9, "bold"),
		)

		# --------------------------------------------------------
		# Canvas con scroll para todo el contenido (por si a futuro
		# se agregan mas secciones y no entran en una sola pantalla)
		# --------------------------------------------------------
		self.main_canvas = tk.Canvas(self, bg=BG_MAIN, highlightthickness=0)
		self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.main_canvas.yview)
		self.scrollable_frame = tk.Frame(self.main_canvas, bg=BG_MAIN)

		# Actualiza la region de scroll cada vez que cambia el contenido
		self.scrollable_frame.bind(
			"<Configure>",
			lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
		)

		# El frame interno ocupa todo el ancho del canvas, asi los
		# widgets que se packean adentro quedan centrados solos
		self._ventana_id = self.main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

		def _ajustar_ancho_contenido(event):
			self.main_canvas.itemconfig(self._ventana_id, width=event.width)
		self.main_canvas.bind("<Configure>", _ajustar_ancho_contenido)

		self.main_canvas.configure(yscrollcommand=self.scrollbar.set)
		self.main_canvas.pack(side="left", fill="both", expand=True)
		self.scrollbar.pack(side="right", fill="y")

	
		# --------------------------------------------------------
		# Titulo principal
		# --------------------------------------------------------
		titulo = tk.Label(
			self.scrollable_frame, text="RECOMENDACIONES",
			bg=GREEN_DARK, fg="white", font=("Segoe UI", 16, "bold"),
			pady=8,
		)
		titulo.pack(pady=(15, 10), padx=20, fill="x")

		# --------------------------------------------------------
		# Seccion: productos con stock minimo
		# --------------------------------------------------------
		titulo_seccion_stock_min = tk.Label(
			self.scrollable_frame,
			text="PRODUCTOS QUE ESTAN CON STOCK MENOR A 5 O ESTAN POR DEBAJO DEL STOCK REQUERIDO SEGUN SU VENTA ULTIMO MES",
			bg=GREEN_MID, fg="white", font=("Segoe UI", 10, "bold"),
			wraplength=1100, justify="center", pady=6,
		)
		titulo_seccion_stock_min.pack(pady=(5, 8), padx=20, fill="x")

		
		cols = ("codigo", "nombre", "marca", "grupo", "tipo", "precio", "stock",
				"Menos de 5 productos", "cant faltante según % ventas")

		self.tv = ttk.Treeview(self.scrollable_frame, columns=cols, show="headings", height=8)
		for c in cols:
			self.tv.heading(c, text=c.capitalize())
			self.tv.column(c, width=120, anchor=tk.CENTER)
		self.tv.pack(padx=20, pady=(0, 20), fill="x")

		# Colores de cada producto segun activo o no (SE MANTIENEN IGUAL, sin tocar)
		self.tv.tag_configure("SI", background="lightgreen")
		self.tv.tag_configure("NO", background="lightcoral")

		self.tv.tag_configure("rojo", background="lightcoral")
		self.tv.tag_configure("amarillo", background="khaki")
		self.tv.tag_configure("verde", background="lightgreen")

		for codigo, nombre, marca, grupo, tipo, precio, stock, col_min_general, col_min_personalizado in self.prod_stock_min:
			# TAG DE FILA
			if col_min_general == "SI" and col_min_personalizado > 0:
				tag = "rojo"
			elif col_min_general == "SI" and col_min_personalizado == 0:
				tag = "amarillo"
			elif col_min_general == "NO" and col_min_personalizado > 0:
				tag = "verde"
			else:
				tag = "normal"

			# EMOJIS
			if col_min_general == "SI":
				col_min_general = "✖ SI"
			else:
				col_min_general = "✔ NO"

			if col_min_personalizado > 0:
				col_min_personalizado = f"✖ {col_min_personalizado}"
			elif col_min_personalizado == 0:
				col_min_personalizado = f"✔ {col_min_personalizado}"

			self.tv.insert("", tk.END, values=(codigo, nombre, marca, grupo, tipo, precio, stock,
												col_min_general, col_min_personalizado), tags=(tag,))

		#################################################################################################################################################
		"""Construimos y agregamos los lacteos en riesgo de vencimiento en un arbol"""
		titulo_seccion_vencimmientos = tk.Label(
			self.scrollable_frame, text="LACTEOS EN PELIGRO DE VENCIMIENTO",
			bg=GREEN_DARK, fg="white", font=("Segoe UI", 11, "bold"), pady=6,
		)
		titulo_seccion_vencimmientos.pack(pady=(5, 8), padx=20, fill="x")

		cols = ("codigo", "nombre", "marca", "grupo", "tipo", "precio", "stock")
		# creamos treeview
		self.tv2 = ttk.Treeview(self.scrollable_frame, columns=cols, show="headings", height=8)
		for c in cols:
			self.tv2.heading(c, text=c.capitalize())
			self.tv2.column(c, width=120, anchor=tk.CENTER)
		self.tv2.pack(padx=20, pady=(0, 20), fill="x")

		for codigo, nombre, marca, grupo, tipo, precio, stock in self.lacteos_riesgo_vencimiento:
			self.tv2.insert("", tk.END, values=(codigo, nombre, marca, grupo, tipo, precio, stock))

		#################################################################################################################################################
		"""Agregamos recomendaciones segun fechas festivas"""
		titulo_seccion_recom_fechas = tk.Label(
			self.scrollable_frame, text="RECOMENDACIONES SEGÚN FECHAS IMPORTANTES",
			bg=GREEN_DARK, fg="white", font=("Segoe UI", 11, "bold"), pady=6,
		)
		titulo_seccion_recom_fechas.pack(pady=(5, 8), padx=20, fill="x")

		if self.recom_segun_fechas:
			for nombre_fecha, lista_recomend in self.recom_segun_fechas.items():
				label_mensaje = tk.Label(
					self.scrollable_frame, text=f"SE ACERCA{nombre_fecha}!!",
					bg=GREEN_MID, fg="white", font=("Segoe UI", 10, "bold"), pady=4,
				)
				label_mensaje.pack(pady=5, padx=20, fill="x")

				for i in range(len(lista_recomend)):
					mensaje = tk.Label(
						self.scrollable_frame, text=f"{lista_recomend[i]}",
						bg=BG_CARD, fg=TXT_DARK,
						highlightbackground=GREEN_LITE, highlightthickness=1,
						pady=4,
					)
					mensaje.pack(pady=3, padx=40, fill="x")
		else:
			label_mensaje = tk.Label(
				self.scrollable_frame, text="NO HAY FECHAS IMPORTANTES PRÓXIMAS",
				bg=BG_CARD, fg=TXT_GRAY, pady=6,
			)
			label_mensaje.pack(pady=(5, 30), padx=20, fill="x")

