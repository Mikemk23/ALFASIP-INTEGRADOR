import threading
import tkinter as tk
from scapy.all import sniff, conf

# Lista global de paquetes
paquetes = []
conf.L3socket  # Usa capa 3 (IP) si no hay WinPcap/Npcap

filtro_activo = ""  # Guardará el filtro de captura

def procesar_paquete(pkt):
    resumen = pkt.summary()
    paquetes.append(resumen)
    if len(paquetes) > 20:
        paquetes.pop(0)

def construir_filtro(ip, puerto, protocolo):
    filtros = []

    if ip:
        filtros.append(f"host {ip}")
    if puerto:
        filtros.append(f"port {puerto}")
    if protocolo:
        filtros.append(protocolo.lower())  # tcp, udp, icmp

    return " and ".join(filtros) if filtros else "ip"

def iniciar_sniffing_con_filtro():
    global filtro_activo
    try:
        sniff(prn=procesar_paquete, store=False, filter=filtro_activo)
    except Exception as e:
        paquetes.append(f"❌ Error en captura: {str(e)}")

def iniciar_captura():
    global filtro_activo
    ip = entrada_ip.get().strip()
    puerto = entrada_puerto.get().strip()
    protocolo = entrada_protocolo.get().strip()

    filtro_activo = construir_filtro(ip, puerto, protocolo)
    paquetes.clear()
    texto.delete(1.0, tk.END)
    texto.insert(tk.END, f"🔍 Capturando con filtro: {filtro_activo}\n")
    hilo = threading.Thread(target=iniciar_sniffing_con_filtro, daemon=True)
    hilo.start()

def actualizar_interfaz():
    texto.delete(1.0, tk.END)
    for pkt in paquetes:
        texto.insert(tk.END, pkt + "\n")
    ventana.after(1000, actualizar_interfaz)

# ------------------ Interfaz ------------------
ventana = tk.Tk()
ventana.title("Monitor de Tráfico con Filtros")
ventana.geometry("700x500")

# Campos para filtros
frame_filtros = tk.Frame(ventana)
frame_filtros.pack(pady=5)

tk.Label(frame_filtros, text="IP:").grid(row=0, column=0)
entrada_ip = tk.Entry(frame_filtros, width=15)
entrada_ip.grid(row=0, column=1, padx=5)

tk.Label(frame_filtros, text="Puerto:").grid(row=0, column=2)
entrada_puerto = tk.Entry(frame_filtros, width=10)
entrada_puerto.grid(row=0, column=3, padx=5)

tk.Label(frame_filtros, text="Protocolo:").grid(row=0, column=4)
entrada_protocolo = tk.Entry(frame_filtros, width=10)
entrada_protocolo.grid(row=0, column=5, padx=5)

boton_iniciar = tk.Button(frame_filtros, text="Iniciar Captura", command=iniciar_captura)
boton_iniciar.grid(row=0, column=6, padx=10)

# Área de texto para mostrar paquetes
texto = tk.Text(ventana, wrap=tk.WORD, bg="black", fg="lime", font=("Consolas", 10))
texto.pack(expand=True, fill=tk.BOTH, padx=10, pady=5)

# Inicia actualización automática
actualizar_interfaz()
ventana.mainloop()
