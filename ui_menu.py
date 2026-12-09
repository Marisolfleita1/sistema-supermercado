import tkinter as tk

class ui_menu(tk.Toplevel):
    def __init__(self, root, Venta, ABM, KPIs, handlers_menu, usuario):
        super().__init__(root) #creá una ventana nueva, que es hija de root
        self.root = root
        self.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.title("Menú Principal")
        self.usuario = usuario
        self.Venta = Venta
        self.ABM = ABM
        self.KPIs = KPIs
        self.handlers_menu = handlers_menu

        # Colores (misma paleta que el login)
        BG_MAIN    = "#f0f7f0"
        BG_CARD    = "#ffffff"
        GREEN_DARK = "#2e7d32"
        GREEN_MID  = "#4caf50"
        GREEN_LITE = "#c8e6c9"
        TXT_DARK   = "#1b5e20"
        TXT_GRAY   = "#546e7a"
        Red_SALIR="#d47f7f"

        # Pantalla completa adaptable
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{sw}x{sh}+0+0")
        self.resizable(True, True)
        self.configure(bg=BG_MAIN)

        # ── HEADER ──────────────────────────────────────────
        header = tk.Frame(self, bg=GREEN_DARK)
        header.pack(fill="x")

        tk.Label(
            header,
            text="🛒 Supermercado",
            bg=GREEN_DARK, fg="#ffffff",
            font=("Segoe UI", 20, "bold"),
            pady=18, padx=24,
        ).pack(side="left")

        tk.Label(
            header,
            text=f"👤  {self.usuario}",
            bg=GREEN_DARK, fg="#a5d6a7",
            font=("Segoe UI", 11),
            padx=24,
        ).pack(side="right")

        # ── BIENVENIDA ───────────────────────────────────────
        tk.Label(
            self,
            text=f"Bienvenido/a, {self.usuario}",
            bg=BG_MAIN, fg=TXT_DARK,
            font=("Segoe UI", 20),
            pady=28,
        ).pack()

        tk.Label(
            self,
            text="¿Qué querés hacer hoy?",
            bg=BG_MAIN, fg=TXT_GRAY,
            font=("Segoe UI", 15),
        ).pack()

        # ── TARJETAS ─────────────────────────────────────────
        cards_frame = tk.Frame(self, bg=BG_MAIN)
        cards_frame.pack(expand=True)

        def make_card(parent, icono, titulo, subtitulo, comando):
            card = tk.Frame(
                parent,
                bg=BG_CARD,
                bd=0,
                highlightthickness=1,
                highlightbackground=GREEN_LITE,
                cursor="hand2",
                width=200,
                height=250,
            )
            card.pack_propagate(False) #No cambia luego segun al tamaño de los widgets que tiene adentro

            tk.Label(card, text=icono, bg=BG_CARD,
                     font=("Segoe UI", 36), pady=18).pack()

            tk.Label(card, text=titulo, bg=BG_CARD, fg=TXT_DARK,
                     font=("Segoe UI", 13, "bold")).pack()

            tk.Label(card, text=subtitulo, bg=BG_CARD, fg=TXT_GRAY,
                     font=("Segoe UI", 9), pady=4).pack()

            btn = tk.Button(
                card, text="Abrir →", command=comando,
                bg=GREEN_DARK, fg="#ffffff",
                font=("Segoe UI", 15, "bold"),
                relief="flat", bd=0, cursor="hand2",
                activebackground=GREEN_MID,
                activeforeground="#ffffff",
                padx=16, pady=6,
            )
            btn.pack(pady=12)

            btn.bind("<Enter>", lambda e: btn.configure(bg=GREEN_MID))
            btn.bind("<Leave>", lambda e: btn.configure(bg=GREEN_DARK))

            return card

        # Datos de cada tarjeta
        opciones = [
            ("🧾", "Ventas",       "Registrar una venta",     "on_activar_ventas", self.Venta),
            ("📦", "Gestión Stock", "ABM de productos",        "on_activar_abm",    self.ABM),
            ("📊", "KPIs",         "Analizar indicadores",    "on_activar_kpis",   self.KPIs),
        ]

        col = 0
        for icono, titulo, sub, handler_key, habilitado in opciones:
            if habilitado:
                card = make_card(
                    cards_frame,
                    icono, titulo, sub,
                    self.handlers_menu[handler_key]
                )
                card.grid(row=0, column=col, padx=20, pady=40)
                col += 1

        # ── FOOTER ───────────────────────────────────────────
        tk.Label(
            self,
            text="© 2026 Supermercado ***",
            bg=BG_MAIN, fg="#b0bec5",
            font=("Segoe UI", 8),
            pady=12,
        ).pack(side="bottom")



        #BOTON SALIR

        btn_salir_frame = tk.Frame(self, bg=BG_MAIN)
        btn_salir_frame.pack(expand=True)
        self.btn_salir=tk.Button(btn_salir_frame, text="Salir",command=self.root.destroy,
                                 bg=Red_SALIR,
                                 fg="white",
                                font=("Segoe UI", 9, "bold"),   # misma tipografía que los otros botones
                                padx=15, pady=9,                 # mismo padding -
                                relief="flat", borderwidth=0,    # saca el relieve/borde gris por defecto
                                activebackground="#8e0000",      # color al presionar
                                activeforeground="white",
                                cursor="hand2",
                             ) 
        self.btn_salir.grid(row=3,column=3)



"""class ui_menu(tk.Toplevel):
    def __init__(self, root,Venta,ABM,KPIs,handlers_menu,usuario): #Handlers
        super().__init__(root)
        self.root=root
       # self.transient(root) #Hace que ui_menu dependa de la ventana raiz
        self.protocol("WM_DELETE_WINDOW", self.root.destroy)
        self.title("Menú")
        self.Venta=Venta
        self.ABM=ABM
        self.KPIs=KPIs
        self.handlers_menu=handlers_menu
        self.usuario=usuario

        self.menu=ttk.Frame(self,width=500, height=500)
        self.menu.pack()
        self.botonVentas=ttk.Button(self.menu, text="Vender",command=self.handlers_menu["on_activar_ventas"]) #command=handlers_menu['activar_ventas']
        self.botonABM=ttk.Button(self.menu, text="Gestionar Stock",command=self.handlers_menu["on_activar_abm"]) #pasar handler
        self.botonKPIs=ttk.Button(self.menu, text="Analizar KPIs",command=self.handlers_menu["on_activar_kpis"]) #,command=handlers_menu['activar_kpis']

        if self.Venta:
            self.botonVentas.grid(row=1,column=2) #ligar a ventana
        if self.ABM:
            self.botonABM.grid(row=2,column=2)
        if self.KPIs:
            self.botonKPIs.grid(row=3,column=2)"""
