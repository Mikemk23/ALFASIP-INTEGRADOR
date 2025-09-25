import threading
import tkinter as tk
from scapy.all import sniff, conf

# Lista global para almacenar paquetes
paquetes = []
conf.L3socket

# Función que se ejecuta cuando llega un paquete
def procesar_paquete(pkt):
    resumen = pkt.summary()
    print(resumen)  # Mostrar en consola
    paquetes.append(resumen)
    if len(paquetes) > 20:  # Limita la lista a los últimos 20 paquetes
        paquetes.pop(0)

# Hilo para captura en segundo plano
def iniciar_sniffing():
    sniff(prn=procesar_paquete, store=False, filter="ip")

# Función que actualiza la interfaz gráfica con los paquetes
def actualizar_interfaz():
    texto.delete(1.0, tk.END)
    for pkt in paquetes:
        texto.insert(tk.END, pkt + "\n")
    ventana.after(1000, actualizar_interfaz)  # Actualiza cada segundo

# Interfaz gráfica con Tkinter
ventana = tk.Tk()
ventana.title("Monitor de Tráfico en Tiempo Real")
ventana.geometry("600x400")

texto = tk.Text(ventana, wrap=tk.WORD)
texto.pack(expand=True, fill=tk.BOTH)

# Inicia el hilo para sniffing
hilo = threading.Thread(target=iniciar_sniffing, daemon=True)
hilo.start()

# Inicia la GUI
actualizar_interfaz()
ventana.mainloop()
