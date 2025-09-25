import tkinter as tk
from tkinter import ttk, messagebox

class ReportsPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg=self.app.styles.light_gray)
        
        # Título
        tk.Label(
            self.frame,
            text="INFORMES",
            font=self.app.styles.title_font,
            fg=self.app.styles.dark_blue,
            bg=self.app.styles.light_gray
        ).pack(pady=(20, 30))
        
        # Opciones de informes
        options_frame = tk.Frame(self.frame, bg=self.app.styles.light_gray)
        options_frame.pack(pady=10)
        
        report_options = [
            ("Generar informe", self.generate_report),
            ("Descargar informe PDF", self.download_pdf),
            ("Material de convención", self.convention_material)
        ]
        
        for i, (text, command) in enumerate(report_options):
            btn = tk.Button(
                options_frame,
                text=text,
                command=command,
                **self.app.styles.primary_button
            )
            btn.grid(row=i, column=0, pady=10, sticky='ew')
        
        # Lista de informes generados
        tk.Label(
            options_frame,
            text="Informes Recientes:",
            font=self.app.styles.text_font,
            bg=self.app.styles.light_gray,
            fg=self.app.styles.dark_text
        ).grid(row=len(report_options), column=0, sticky='w', pady=(20, 5))
        
        self.report_list = ttk.Treeview(options_frame, columns=('Date', 'Type'), selectmode='browse')
        self.report_list.heading('#0', text='Nombre')
        self.report_list.heading('Date', text='Fecha')
        self.report_list.heading('Type', text='Tipo')
        self.report_list.grid(row=len(report_options)+1, column=0, sticky='ew')
        
        # Datos de ejemplo
        self.populate_reports()
    
    def populate_reports(self):
        reports = [
            ('Reporte Mensual', '2023-05-15', 'PDF'),
            ('Análisis de Seguridad', '2023-05-10', 'Excel'),
            ('Auditoría Sistema', '2023-05-01', 'Word')
        ]
        
        for report in reports:
            self.report_list.insert('', 'end', text=report[0], values=(report[1], report[2]))
    
    def generate_report(self):
        messagebox.showinfo("Generar Informe", "Se generará un nuevo informe")
    
    def download_pdf(self):
        messagebox.showinfo("Descargar PDF", "Preparando descarga del informe en PDF")
    
    def convention_material(self):
        messagebox.showinfo("Material Convención", "Accediendo a materiales de convención")
    
    def show(self):
        self.frame.pack(fill='both', expand=True)
    
    def hide(self):
        self.frame.pack_forget()