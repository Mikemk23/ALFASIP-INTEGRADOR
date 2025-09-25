import tkinter as tk
from tkinter import ttk

class TrafficPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg=self.app.styles.light_gray)
        
        # Título principal
        tk.Label(
            self.frame,
            text="Control de Tráfico",
            font=self.app.styles.title_font,
            fg=self.app.styles.dark_blue,
            bg=self.app.styles.light_gray
        ).pack(pady=(20, 10))
        
        # Notebook (pestañas)
        self.notebook = ttk.Notebook(self.frame)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Pestaña 1: Lista de bloqueo/permisos
        self.create_block_list_tab()
        
        # Pestaña 2: Reglas activas
        self.create_active_rules_tab()
        
        # NOTA: Se ha eliminado el botón "Volver" aquí
    
    def create_block_list_tab(self):
        """Crea la pestaña de lista de bloqueo/permisos"""
        tab = tk.Frame(self.notebook, bg=self.app.styles.light_gray)
        self.notebook.add(tab, text="Lista de Bloqueo/Permisos")
        
        tk.Label(
            tab,
            text="Lista de bloqueo / permisos",
            font=('Helvetica', 12, 'bold'),
            bg=self.app.styles.light_gray,
            fg=self.app.styles.dark_text
        ).pack(pady=(10, 15))
        
        # Treeview para mostrar IPs
        tree_frame = tk.Frame(tab, bg=self.app.styles.light_gray)
        tree_frame.pack(fill='both', expand=True, padx=20, pady=5)
        
        columns = ('ip', 'status')
        self.ip_tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
        self.ip_tree.heading('ip', text='Dirección IP')
        self.ip_tree.heading('status', text='Estado')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.ip_tree.yview)
        self.ip_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        self.ip_tree.pack(fill='both', expand=True)
        
        # Datos de ejemplo
        self.ip_tree.insert('', 'end', values=('192.168.0.10', 'BLOQUEADO'))
        self.ip_tree.insert('', 'end', values=('192.168.0.11', 'PERMITIDO'))
        
        # Botones
        btn_frame = tk.Frame(tab, bg=self.app.styles.light_gray)
        btn_frame.pack(pady=(15, 10))
        
        tk.Button(
            btn_frame,
            text="Agregar nueva regla",
            command=self.add_new_rule,
            **self.app.styles.primary_button
        ).pack(side='left', padx=10)
        
        tk.Button(
            btn_frame,
            text="Guardar cambios",
            command=self.save_rules,
            **self.app.styles.secondary_button
        ).pack(side='left', padx=10)
    
    def create_active_rules_tab(self):
        """Crea la pestaña de reglas activas"""
        tab = tk.Frame(self.notebook, bg=self.app.styles.light_gray)
        self.notebook.add(tab, text="Reglas Activas")
        
        tk.Label(
            tab,
            text="Habilitar y deshabilitar reglas",
            font=('Helvetica', 12, 'bold'),
            bg=self.app.styles.light_gray,
            fg=self.app.styles.dark_text
        ).pack(pady=(10, 15))
        
        # Checkboxes para reglas
        rules_frame = tk.Frame(tab, bg=self.app.styles.light_gray)
        rules_frame.pack(fill='both', expand=True, padx=20, pady=5)
        
        self.rule_vars = []
        rules = [
            ("Bloquear puerto 80", 1),
            ("Permitir IP 192.168.0.100", 1),
            ("Desactivar DHCP", 0)
        ]
        
        for text, default in rules:
            var = tk.IntVar(value=default)
            cb = tk.Checkbutton(
                rules_frame,
                text=text,
                variable=var,
                font=('Helvetica', 10),
                bg=self.app.styles.light_gray,
                activebackground=self.app.styles.light_gray
            )
            cb.pack(anchor='w', pady=5)
            self.rule_vars.append((text, var))
        
        # Separador
        ttk.Separator(tab, orient='horizontal').pack(fill='x', padx=20, pady=10)
        
        # Botón Aplicar
        tk.Button(
            tab,
            text="Aplicar Cambios",
            command=self.apply_rules,
            **self.app.styles.primary_button
        ).pack(pady=(5, 10))
    
    def add_new_rule(self):
        """Placeholder para agregar regla"""
        print("Funcionalidad: Agregar nueva regla")
    
    def save_rules(self):
        """Placeholder para guardar reglas"""
        print("Funcionalidad: Guardar cambios en reglas")
    
    def apply_rules(self):
        """Placeholder para aplicar reglas"""
        for rule, var in self.rule_vars:
            print(f"{rule}: {'Activada' if var.get() else 'Desactivada'}")
    
    def show(self):
        self.frame.pack(fill='both', expand=True)
    
    def hide(self):
        self.frame.pack_forget()