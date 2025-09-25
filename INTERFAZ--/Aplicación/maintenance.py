import tkinter as tk
from tkinter import messagebox

class MaintenancePage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg=self.app.styles.light_gray)
        
        # Título
        tk.Label(
            self.frame,
            text="MANTENIMIENTO",
            font=self.app.styles.title_font,
            fg=self.app.styles.dark_blue,
            bg=self.app.styles.light_gray
        ).pack(pady=(20, 30))
        
        # Opciones de mantenimiento
        options_frame = tk.Frame(self.frame, bg=self.app.styles.light_gray)
        options_frame.pack(pady=20)
        
        options = [
            ("Control de retrato", self.control_retrato),
            ("Internet", self.internet_config),
            ("Configuración", self.system_config)
        ]
        
        for i, (text, command) in enumerate(options):
            btn = tk.Button(
                options_frame,
                text=text,
                command=command,
                **self.app.styles.primary_button
            )
            btn.grid(row=i, column=0, pady=10, sticky='ew')
    
    def control_retrato(self):
        messagebox.showinfo("Control de Retrato", "Acceso a controles de retrato")
    
    def internet_config(self):
        messagebox.showinfo("Configuración Internet", "Configuración de red y conectividad")
    
    def system_config(self):
        messagebox.showinfo("Configuración Sistema", "Ajustes del sistema principal")
    
    def show(self):
        self.frame.pack(fill='both', expand=True)
    
    def hide(self):
        self.frame.pack_forget()