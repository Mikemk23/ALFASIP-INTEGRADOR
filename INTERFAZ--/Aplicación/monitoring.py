import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class MonitoringPage:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.frame = tk.Frame(parent, bg=self.app.styles.light_gray)
        
        # Título
        tk.Label(
            self.frame,
            text="Tráfico en Tiempo Real",
            font=self.app.styles.title_font,
            fg=self.app.styles.dark_blue,
            bg=self.app.styles.light_gray
        ).pack(pady=(20, 15))
        
        # Contenedor principal
        content_frame = tk.Frame(self.frame, bg=self.app.styles.light_gray)
        content_frame.pack(fill='both', expand=True, padx=20, pady=5)
        
        # Gráfico estático
        self.create_static_chart(content_frame)
        
        # Sección de datos de tiempo
        time_frame = tk.Frame(content_frame, bg=self.app.styles.light_gray)
        time_frame.pack(fill='x', pady=(10, 0))
        
        tk.Label(
            time_frame,
            text="Bytes por segundo",
            font=('Helvetica', 10, 'bold'),
            bg=self.app.styles.light_gray,
            fg=self.app.styles.dark_text
        ).pack(anchor='w')
        
        # Lista de tiempos (como en tu imagen)
        times = [
            "0:09:49 p.m.",
            "9:09:50 p.m.",
            "9:09:51 p.m.",
            "9:09:52 p.m."
        ]
        
        for t in times:
            tk.Label(
                time_frame,
                text=t,
                font=('Helvetica', 9),
                bg=self.app.styles.light_gray,
                fg=self.app.styles.dark_text
            ).pack(anchor='w', pady=(2, 0))
        
    
    def create_static_chart(self, parent_frame):
        """Crea un gráfico estático simple"""
        chart_frame = tk.Frame(parent_frame, bg=self.app.styles.light_gray)
        chart_frame.pack(fill='both', expand=True)
        
        fig, ax = plt.subplots(figsize=(8, 3), facecolor=self.app.styles.light_gray)
        ax.set_facecolor(self.app.styles.light_gray)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.plot([0, 1], [0.5, 0.5], color=self.app.styles.dark_blue, linewidth=2)
        
        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def go_back(self):
        """Método para volver atrás compatible con diferentes estructuras"""
        # Intenta primero el método show_main_page si existe
        if hasattr(self.app, 'show_main_page'):
            self.app.show_main_page()
        # Alternativa común: mostrar la página principal
        elif hasattr(self.app, 'show_page') and hasattr(self.app, 'pages'):
            self.app.show_page("main")
        # Como último recurso, oculta esta página
        else:
            self.hide()
    
    def show(self):
        self.frame.pack(fill='both', expand=True)
    
    def hide(self):
        self.frame.pack_forget()