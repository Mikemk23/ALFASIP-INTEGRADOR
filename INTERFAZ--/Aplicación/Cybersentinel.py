import tkinter as tk
from styles import AppStyles
from login import LoginPage
from register import RegisterPage
from monitoring import MonitoringPage
from maintenance import MaintenancePage
from traffic import TrafficPage
from reports import ReportsPage
from configuration import ConfigurationPage

class CyberSentinelApp:
    def __init__(self, root):
        self.root = root
        self.styles = AppStyles()
        self.current_user = None
        self.pages = {}
        
        self.setup_window()
        self.setup_navbar()
        self.setup_pages()
        self.show_page("login")  # Mostrar login directamente
    
    def setup_window(self):
        """Configura la ventana principal de la aplicación"""
        self.root.title("CYBERSENTINEL ALFA")
        self.root.state('zoomed')
        self.root.configure(bg=self.styles.light_gray)
    
    def setup_navbar(self):
        """Configura la barra de navegación superior"""
        self.navbar = tk.Frame(
            self.root,
            bg=self.styles.dark_blue,
            height=50
        )
        
        # Línea decorativa inferior
        tk.Frame(
            self.navbar,
            bg=self.styles.light_blue,
            height=2
        ).pack(fill='x', side='bottom')

        # Contenedor central para los botones
        self.nav_center = tk.Frame(
            self.navbar,
            bg=self.styles.dark_blue
        )
        self.nav_center.pack(expand=True)
        
        # Botones de navegación (sin "INICIO")
        nav_buttons = [
            ("MONITOREO", "monitoring"),
            ("MANTENIMIENTO", "maintenance"),
            ("CONTROL TRÁFICO", "traffic"),
            ("INFORMES", "reports"),
            ("CONFIGURACIÓN", "configuration"),
            ("CERRAR SESIÓN", "logout")
        ]
        
        for text, page in nav_buttons:
            btn = tk.Button(
                self.nav_center,
                text=text,
                command=lambda p=page: self.show_page(p) if p != "logout" else self.logout(),
                **{
                    'bg': self.styles.medium_blue,
                    'fg': self.styles.light_text,
                    'font': self.styles.button_font,
                    'padx': 15,
                    'pady': 8,
                    'borderwidth': 0,
                    'activebackground': self.styles.light_blue,
                    'relief': 'flat'
                }
            )
            btn.pack(side='left', padx=5, pady=5)
    
    def setup_pages(self):
        """Configura todas las páginas de la aplicación"""
        container = tk.Frame(self.root)
        container.pack(fill='both', expand=True)
        
        self.pages = {
            "login": LoginPage(container, self),
            "register": RegisterPage(container, self),
            "monitoring": MonitoringPage(container, self),
            "maintenance": MaintenancePage(container, self),
            "traffic": TrafficPage(container, self),
            "reports": ReportsPage(container, self),
            "configuration": ConfigurationPage(container, self)
        }
    
    def show_page(self, page_name):
        """
        Muestra la página solicitada y oculta las demás
        """
        # Ocultar todas las páginas primero
        for page in self.pages.values():
            page.hide()
        
        # Mostrar la página solicitada
        self.pages[page_name].show()
        
        # Mostrar navbar solo para páginas principales (no login/register)
        if page_name not in {"login", "register"}:
            self.navbar.pack(fill='x')
        else:
            self.navbar.pack_forget()
    
    def logout(self):
        """Cierra la sesión del usuario actual y muestra la página de login"""
        self.current_user = None
        self.show_page("login")

if __name__ == "__main__":
    root = tk.Tk()
    app = CyberSentinelApp(root)
    root.mainloop()