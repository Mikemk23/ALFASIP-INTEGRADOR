from tkinter import font as tkfont

class AppStyles:
    def __init__(self):
        # Fuentes
        self.logo_font = tkfont.Font(family="Helvetica", size=24, weight="bold")
        self.title_font = tkfont.Font(family="Arial", size=18, weight="bold")
        self.button_font = tkfont.Font(family="Arial", size=12, weight="bold")
        self.text_font = tkfont.Font(family="Arial", size=10)
        
        # Colores
        self.dark_blue = "#0f98f8"
        self.medium_blue = "#0f98f8"
        self.light_blue = "#0f98f8"
        self.accent_red = "#c62828"
        self.light_gray = "#f5f5f5"
        self.dark_text = "#212121"
        self.light_text = "#ffffff"
        
        # Estilos de componentes
        self.primary_button = {
            'bg': self.medium_blue,
            'fg': self.light_text,
            'font': self.button_font,
            'padx': 20,
            'pady': 10,
            'borderwidth': 0,
            'activebackground': self.light_blue
        }
        
        self.secondary_button = {
            'bg': self.accent_red,
            'fg': self.light_text,
            'font': self.button_font,
            'padx': 15,
            'pady': 8,
            'borderwidth': 0,
            'activebackground': "#b71c1c"
        }
        
        self.navbar_style = {
            'bg': self.dark_blue,
            'fg': self.light_text,
            'font': self.button_font,
            'padx': 10,
            'pady': 5,
            'borderwidth': 0,
            'activebackground': self.light_blue
        }
        
        # ESTILOS NUEVOS AÑADIDOS:
        self.text_style = {
            'font': self.text_font,
            'bg': self.light_gray,
            'fg': self.dark_text
        }
        
        self.entry_style = {
            'font': self.text_font,
            'bg': "white",
            'fg': self.dark_text,
            'relief': 'flat',
            'highlightthickness': 1,
            'highlightcolor': self.medium_blue,
            'highlightbackground': "#bdbdbd"
        }

        
        self.subtitle_font = tkfont.Font(family="Arial", size=12, weight="bold")
        self.section_style = {
            'bg': self.light_gray,
            'fg': self.dark_blue,
            'font': self.subtitle_font,
            'relief': 'groove',
            'borderwidth': 2
}