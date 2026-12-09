import tkinter as tk
from tkinter import messagebox
from exceptions import *

class ui_login:#Clase que administra la ventana raiz
    def __init__(self, root, ingreso):
        self.root = root
        self.root.title("Supermercado - Login")
        self.ingreso=ingreso

        # Colores
        BG_MAIN    = "#f0f7f0"   # verde muy claro (fondo general)
        BG_CARD    = "#ffffff"   # blanco (tarjeta central)
        GREEN_DARK = "#2e7d32"   # verde oscuro (header y botón)
        GREEN_MID  = "#4caf50"   # verde medio (hover/acento)
        GREEN_LITE = "#c8e6c9"   # verde pastel (bordes/inputs)
        TXT_DARK   = "#1b5e20"   # texto oscuro verde
        TXT_GRAY   = "#546e7a"   # texto gris suave

        # Fuentes
        font_title  = ("Segoe UI", 18, "bold")
        font_label  = ("Segoe UI", 10)
        font_entry  = ("Segoe UI", 11)
        font_button = ("Segoe UI", 11, "bold")

        # --- Fondo principal adaptable ---
        self.root.configure(bg=BG_MAIN)
        self.root.resizable(True, True)
        w = self.root.winfo_screenwidth()
        h = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{0}+{0}")
        self.root.minsize(320, 400)

        # --- Contenedor principal que expande ---
        outer = tk.Frame(self.root, bg=BG_MAIN)
        outer.pack(fill="both", expand=True)

        # Hace que la tarjeta se centre verticalmente    ## 3X3
        outer.rowconfigure(0, weight=1)
        outer.rowconfigure(2, weight=1)
        outer.columnconfigure(0, weight=1)
        outer.columnconfigure(2, weight=1)

        # --- Tarjeta central ---
        card = tk.Frame(
            outer,
            bg=BG_CARD,
            bd=0,
            highlightthickness=1,
            highlightbackground=GREEN_LITE,
        )
        card.grid(row=1, column=1, padx=20, pady=20, sticky="nsew")
        outer.columnconfigure(1, weight=0)  # la tarjeta no estira   #Queda del tamaño de lo que tiene adentro
        outer.rowconfigure(1, weight=0)

        # --- Header verde ---
        header = tk.Frame(card, bg=GREEN_DARK)
        header.pack(fill="x")

        tk.Label(header,text="🛒  Supermercado ***",bg=GREEN_DARK,fg="#ffffff",font=font_title,pady=22,).pack()

        tk.Label(
            header,
            text="Iniciá sesión para continuar",
            bg=GREEN_DARK,
            fg="#a5d6a7",
            font=("Segoe UI", 9),
            pady=0,
        ).pack()

        tk.Frame(header, height=16, bg=GREEN_DARK).pack()  # espaciado inferior(frame vacio de 16 pixelss)

        # --- Cuerpo del formulario ---
        body = tk.Frame(card, bg=BG_CARD)
        body.pack(fill="both", expand=True, padx=36, pady=30)

        def make_label(text):
            return tk.Label(body, text=text, bg=BG_CARD, fg=TXT_GRAY, font=font_label, anchor="w")

        def make_entry(var, show=None):
            e = tk.Entry(
                body,
                textvariable=var,
                font=font_entry,
                bg="#f9fbe7",
                fg=TXT_DARK,
                relief="flat",
                bd=0,
                highlightthickness=1,
                highlightbackground=GREEN_LITE,
                highlightcolor=GREEN_MID,
                show=show or "",
            )
            return e

        # Usuario
        make_label("Usuario").pack(fill="x", pady=(0, 4))
        self.username = tk.StringVar()
        entry_user = make_entry(self.username)
        entry_user.pack(fill="x", ipady=8, pady=(0, 16))

        # Contraseña
        make_label("Contraseña").pack(fill="x", pady=(0, 4))
        self.password = tk.StringVar()
        entry_pass = make_entry(self.password, show="●")
        entry_pass.pack(fill="x", ipady=8, pady=(0, 28))

        # Botón
        btn = tk.Button(
            body,
            text="Ingresar",
            command=self.ingreso_usuario,
            bg=GREEN_DARK,
            fg="#ffffff",
            font=font_button,
            relief="flat",
            bd=0,
            cursor="hand2",
            pady=10,
        )
        btn.pack(fill="x")

        # Hover effect en el botón
        btn.bind("<Enter>", lambda e: btn.configure(bg=GREEN_MID))
        btn.bind("<Leave>", lambda e: btn.configure(bg=GREEN_DARK))

        # Footer sutil
        tk.Label(
            card,
            text="© 2026 Supermercado ***",
            bg=BG_CARD,
            fg="#b0bec5",
            font=("Segoe UI", 8),
        ).pack(pady=(0, 12))


    def ingreso_usuario(self):   #PORQUE NO STA COMO ATRIBUT
        try:
            usuario=self.username.get()  # Obtiene las credenciales ingresadas por el usuario.
            password=self.password.get()
            self.ingreso(usuario,password)
        except UsuarioNoEncontradoError as e:
            messagebox.showerror('Usuario no encontrado', str(e))
        except Exception as e:
            messagebox.showerror('Error inesperado', str(e))


""" def __init__(self,root,ingreso):
        self.root=root


        self.form=ttk.Frame(self.root, width=500, height=500)
        self.form.pack()

        self.label_username=ttk.Label(self.form, text="Username")
        self.label_username.grid(row=0,column=1)
        self.username=tk.StringVar()
        self.entry_username=ttk.Entry(self.form, textvariable=self.username)
        self.entry_username.grid(row=1,column=1)


        self.label_password=ttk.Label(self.form, text="Password")
        self.label_password.grid(row=3,column=1)
        self.password=tk.StringVar()
        self.entry_password=ttk.Entry(self.form, textvariable=self.password)
        self.entry_password.grid(row=4,column=1)

        self.button=ttk.Button(self.form,text="Ingresar",command=ingreso)
        self.button.grid(row=6,column=1)"""

