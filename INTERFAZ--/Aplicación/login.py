import tkinter as tk
from tkinter import messagebox

class LoginPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg=self.app.styles.light_gray, padx=40, pady=40)
        
        # Contenedor principal
        main_container = tk.Frame(self.frame, bg=self.app.styles.light_gray)
        main_container.pack(expand=True)
        
        # Logo
        tk.Label(
            main_container,
            text="CYBERSENTINEL\nALFA FW",
            font=self.app.styles.logo_font,
            fg=self.app.styles.dark_blue,
            bg=self.app.styles.light_gray,
            justify='center'
        ).pack(pady=(0, 40))
        
        # Formulario
        form_frame = tk.Frame(main_container, bg=self.app.styles.light_gray)
        form_frame.pack()
        
        # Campo Usuario
        tk.Label(
            form_frame,
            text="USUARIO",
            **self.app.styles.text_style
        ).grid(row=0, column=0, sticky='w', pady=(0, 5))
        
        self.user_entry = tk.Entry(
            form_frame,
            **self.app.styles.entry_style,
            width=25
        )
        self.user_entry.grid(row=1, column=0, pady=(0, 15))
        
        # Campo Contraseña
        tk.Label(
            form_frame,
            text="CONTRASEÑA",
            **self.app.styles.text_style
        ).grid(row=2, column=0, sticky='w', pady=(0, 5))
        
        self.pass_entry = tk.Entry(
            form_frame,
            **self.app.styles.entry_style,
            width=25,
            show="•"
        )
        self.pass_entry.grid(row=3, column=0, pady=(0, 20))
        
        # Botones
        btn_frame = tk.Frame(main_container, bg=self.app.styles.light_gray)
        btn_frame.pack()
        
        tk.Button(
            btn_frame,
            text="Iniciar Sesión",
            command=self.attempt_login,
            **self.app.styles.primary_button
        ).pack(side='left', padx=10)
        
        tk.Button(
            btn_frame,
            text="Registrarse",
            command=lambda: self.app.show_page("register"),
            **self.app.styles.secondary_button
        ).pack(side='left', padx=10)
        
        # Configurar eventos
        self.pass_entry.bind('<Return>', lambda event: self.attempt_login())
    
    def attempt_login(self):
        """Intenta autenticar al usuario"""
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror(
                "Error",
                "Debe ingresar usuario y contraseña",
                parent=self.frame
            )
            return
        
        # SIMULACIÓN: Usuario y contraseña de prueba
        # (Reemplaza esto con tu lógica real de autenticación)
        if username == "admin" and password == "admin123":
            self.app.current_user = username
            self.app.show_page("monitoring")  # Redirige directamente a monitoreo
        else:
            messagebox.showerror(
                "Error de Autenticación",
                "Credenciales incorrectas",
                parent=self.frame
            )
            self.pass_entry.delete(0, tk.END)
            self.pass_entry.focus()
    
    def show(self):
        self.frame.pack(fill='both', expand=True)
        self.user_entry.focus()
    
    def hide(self):
        self.frame.pack_forget()