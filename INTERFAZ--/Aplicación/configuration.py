import tkinter as tk
from tkinter import ttk

class ConfigurationPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg=self.app.styles.light_gray, padx=20, pady=20)
        
        # Título
        tk.Label(
            self.frame,
            text="CONFIGURACIÓN DEL SISTEMA",
            font=self.app.styles.title_font,
            fg=self.app.styles.dark_blue,
            bg=self.app.styles.light_gray
        ).pack(pady=(0, 30))
        
        # Panel de configuración
        config_frame = tk.Frame(self.frame, bg=self.app.styles.light_gray)
        config_frame.pack(fill='both', expand=True)
        
        # Secciones de configuración
        sections = [
            {"title": "Preferencias de Usuario", "options": [
                "Tema oscuro/claro", 
                "Idioma del sistema",
                "Notificaciones"
            ]},
            {"title": "Configuración de Red", "options": [
                "Dirección IP", 
                "DNS",
                "Proxy"
            ]},
            {"title": "Seguridad", "options": [
                "Autenticación en dos pasos", 
                "Registro de actividad",
                "Permisos de usuario"
            ]}
        ]
        
        for i, section in enumerate(sections):
            # Marco para cada sección
            section_frame = tk.LabelFrame(
                config_frame,
                text=section["title"],
                font=self.app.styles.subtitle_font,
                bg=self.app.styles.light_gray,
                fg=self.app.styles.dark_blue,
                padx=10,
                pady=10
            )
            section_frame.grid(row=0, column=i, padx=10, pady=5, sticky='nsew')
            
            # Opciones de configuración
            for j, option in enumerate(section["options"]):
                tk.Label(
                    section_frame,
                    text=f"• {option}",
                    font=self.app.styles.text_font,
                    bg=self.app.styles.light_gray,
                    fg=self.app.styles.dark_text,
                    anchor='w'
                ).grid(row=j, column=0, sticky='w', pady=2)
                
                # Controles según el tipo de opción
                if "Tema" in option:
                    ttk.Combobox(
                        section_frame,
                        values=["Oscuro", "Claro", "Automático"],
                        width=15
                    ).grid(row=j, column=1, padx=5)
                elif "DNS" in option or "Proxy" in option:
                    tk.Entry(section_frame, width=20).grid(row=j, column=1, padx=5)
                else:
                    ttk.Checkbutton(section_frame).grid(row=j, column=1)
            
            config_frame.columnconfigure(i, weight=1)
    
    def show(self):
        self.frame.pack(fill='both', expand=True)
    
    def hide(self):
        self.frame.pack_forget()