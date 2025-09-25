import tkinter as tk
from tkinter import messagebox

class RegisterPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg=self.app.styles.light_gray)
        
        # Título
        tk.Label(
            self.frame,
            text="REGISTRARSE",
            font=self.app.styles.title_font,
            fg=self.app.styles.dark_blue,
            bg=self.app.styles.light_gray
        ).pack(pady=(30, 20))
        
        # Formulario
        form_frame = tk.Frame(self.frame, bg=self.app.styles.light_gray)
        form_frame.pack(pady=10)
        
        # Campos de registro
        fields = [
            ("Nombre Completo", ""),
            ("Correo Electrónico", ""),
            ("Usuario", ""),
            ("Contraseña", ""),
            ("Confirmar Contraseña", "")
        ]
        
        self.entries = {}
        for i, (label, placeholder) in enumerate(fields):
            tk.Label(
                form_frame,
                text=label,
                font=self.app.styles.text_font,
                bg=self.app.styles.light_gray,
                fg=self.app.styles.dark_text
            ).grid(row=i*2, column=0, sticky='w', pady=(5, 0))
            
            entry = tk.Entry(
                form_frame,
                font=self.app.styles.text_font,
                bg="white",
                fg=self.app.styles.dark_text,
                relief='flat',
                highlightthickness=1,
                highlightcolor=self.app.styles.medium_blue
            )
            entry.insert(0, placeholder)
            if "Contraseña" in label:
                entry.config(show="*")
            entry.grid(row=i*2+1, column=0, ipady=5, pady=(0, 15), sticky='ew')
            self.entries[label] = entry
        
        # Botones inferiores
        btn_frame = tk.Frame(self.frame, bg=self.app.styles.light_gray)
        btn_frame.pack(pady=20)
        
        tk.Button(
            btn_frame,
            text="Registrarse",
            command=self.attempt_register,
            **self.app.styles.primary_button
        ).pack(side='left', padx=10)
        
        tk.Button(
            btn_frame,
            text="Volver",
            command=lambda: self.app.show_page("login"),
            **self.app.styles.secondary_button
        ).pack(side='left', padx=10)
    
    def attempt_register(self):
        # Validación básica
        if not all(entry.get() for entry in self.entries.values()):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
            
        if self.entries["Contraseña"].get() != self.entries["Confirmar Contraseña"].get():
            messagebox.showerror("Error", "Las contraseñas no coinciden")
            return
            
        messagebox.showinfo("Éxito", "Registro completado")
        self.app.show_page("login")
    
    def show(self):
        self.frame.pack(fill='both', expand=True)
        # Asegurarse de ocultar la barra de navegación
        if hasattr(self.app, 'navbar'):
            self.app.navbar.pack_forget()
    
    def hide(self):
        self.frame.pack_forget()
