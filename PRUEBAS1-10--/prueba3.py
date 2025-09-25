import threading
import tkinter as tk
from scapy.all import sniff, conf

# Usar capa 3 (evita errores sin WinPcap)
conf.L3socket

paquetes = []
filtro_activo = ""

def procesar_paquete(pkt):
    resumen = pkt.summary()
    paquetes.append(resumen)
    if len(paquetes) > 100:
        paquetes.pop(0)

# Construcción flexible del filtro
def construir_filtro(red, puertos, protocolos):
    partes = []

    # Red o IP (acepta subred)
    if red:
        partes.append(f"net {red}")

    # Varios puertos separados por coma
    if puertos:
        puertos_lista = [p.strip() for p in puertos.split(",") if p.strip().isdigit()]
        if puertos_lista:
            ports_expr = " or ".join(f"port {p}" for p in puertos_lista)
            partes.append(f"({ports_expr})")

    # Varios protocolos separados por coma
    if protocolos:
        protos_lista = [proto.strip().lower() for proto in protocolos.split(",") if proto.strip()]
        protos_expr = " or ".join(protos_lista)
        partes.append(f"({protos_expr})")

    return " and ".join(partes) if partes else "ip"

def iniciar_sniffing_con_filtro():
    global filtro_activo
    try:
        sniff(prn=procesar_paquete, store=False, filter=filtro_activo)
    except Exception as e:
        paquetes.append(f"❌ Error en captura: {str(e)}")

def iniciar_captura():
    global filtro_activo
    red = entrada_red.get().strip()
    puertos = entrada_puertos.get().strip()
    protocolos = entrada_protocolos.get().strip()

    filtro_activo = construir_filtro(red, puertos, protocolos)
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

def mostrar_mensaje(msg):
    texto.delete(1.0, tk.END)
    texto.insert(tk.END, msg + "\n")

# ------------------ Interfaz ------------------
ventana = tk.Tk()
ventana.title("Monitor de Tráfico con Filtros Avanzados")
ventana.geometry("780x500")

frame_filtros = tk.Frame(ventana)
frame_filtros.pack(pady=5)

tk.Label(frame_filtros, text="Red (IP/Subred):").grid(row=0, column=0)
entrada_red = tk.Entry(frame_filtros, width=18)
entrada_red.grid(row=0, column=1, padx=5)

tk.Label(frame_filtros, text="Puertos (coma):").grid(row=0, column=2)
entrada_puertos = tk.Entry(frame_filtros, width=15)
entrada_puertos.grid(row=0, column=3, padx=5)

tk.Label(frame_filtros, text="Protocolos (coma):").grid(row=0, column=4)
entrada_protocolos = tk.Entry(frame_filtros, width=15)
entrada_protocolos.grid(row=0, column=5, padx=5)

boton_iniciar = tk.Button(frame_filtros, text="Iniciar Captura", command=iniciar_captura)
boton_iniciar.grid(row=0, column=6, padx=10)

texto = tk.Text(ventana, wrap=tk.WORD, bg="black", fg="lime", font=("Consolas", 10))
texto.pack(expand=True, fill=tk.BOTH, padx=10, pady=5)

actualizar_interfaz()
ventana.mainloop()
