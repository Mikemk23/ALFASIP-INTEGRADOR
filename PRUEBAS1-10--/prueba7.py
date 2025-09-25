import threading
import tkinter as tk
from scapy.all import sniff, conf

conf.L3socket  # usar capa 3

paquetes = []
filtro_activo = ""

def procesar_paquete(pkt):
    if pkt.haslayer("IP"):
        ip_origen = pkt["IP"].src
        ip_destino = pkt["IP"].dst
        protocolo = "IP"
        descripcion = "Tráfico desconocido"
        detalle = ""

        if pkt.haslayer("TCP"):
            protocolo = "TCP"
            sport = pkt["TCP"].sport
            dport = pkt["TCP"].dport
            detalle = f"{ip_origen}:{sport} → {ip_destino}:{dport}"

            if dport == 80 or sport == 80:
                descripcion = "🌐 Navegación Web (HTTP)"
            elif dport == 443 or sport == 443:
                descripcion = "🔐 Navegación Segura (HTTPS)"
            else:
                descripcion = "📩 Comunicación TCP genérica"

        elif pkt.haslayer("UDP"):
            protocolo = "UDP"
            sport = pkt["UDP"].sport
            dport = pkt["UDP"].dport
            detalle = f"{ip_origen}:{sport} → {ip_destino}:{dport}"

            if dport == 53 or sport == 53:
                descripcion = "🔍 Consulta DNS"
            else:
                descripcion = "📨 Comunicación UDP genérica"

        elif pkt.haslayer("ICMP"):
            protocolo = "ICMP"
            tipo = pkt["ICMP"].type
            detalle = f"{ip_origen} → {ip_destino}"

            if tipo == 8:
                descripcion = "📶 Solicitud de Ping (Echo Request)"
            elif tipo == 0:
                descripcion = "📶 Respuesta de Ping (Echo Reply)"
            else:
                descripcion = f"📶 Mensaje ICMP tipo {tipo}"

        else:
            detalle = f"{ip_origen} → {ip_destino}"
            descripcion = "📄 Tráfico IP sin capa conocida"

        resumen = f"""
───────────────
📡 Protocolo: {protocolo}
📥 Origen:    {ip_origen}
📤 Destino:   {ip_destino}
🌐 Conexión:  {detalle}
📘 Acción:    {descripcion}
───────────────
"""
    else:
        resumen = "\n[❗] Paquete sin capa IP (no analizado)"

    paquetes.append(resumen.strip())
    if len(paquetes) > 10:
        paquetes.pop(0)




# Construye el filtro: si no hay puerto o protocolo, no se filtra por eso
def construir_filtro(red, puertos, protocolos):
    partes = []

    # IP o red
    if red:
        partes.append(f"net {red}")

    # Puertos (opcional)
    if puertos:
        puertos_lista = [p.strip() for p in puertos.split(",") if p.strip().isdigit()]
        if puertos_lista:
            ports_expr = " or ".join(f"port {p}" for p in puertos_lista)
            partes.append(f"({ports_expr})")

    # Protocolos (opcional)
    if protocolos:
        protos_lista = [proto.strip().lower() for proto in protocolos.split(",") if proto.strip()]
        if protos_lista:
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

# Interfaz gráfica
ventana = tk.Tk()
ventana.title("Monitor de Tráfico con Filtros Avanzados")
ventana.geometry("780x500")

frame_filtros = tk.Frame(ventana)
frame_filtros.pack(pady=5)

tk.Label(frame_filtros, text="Red (IP/Subred):").grid(row=0, column=0)
entrada_red = tk.Entry(frame_filtros, width=18)
entrada_red.grid(row=0, column=1, padx=5)

tk.Label(frame_filtros, text="Puertos (opcional, coma):").grid(row=0, column=2)
entrada_puertos = tk.Entry(frame_filtros, width=15)
entrada_puertos.grid(row=0, column=3, padx=5)

tk.Label(frame_filtros, text="Protocolos (opcional, coma):").grid(row=0, column=4)
entrada_protocolos = tk.Entry(frame_filtros, width=15)
entrada_protocolos.grid(row=0, column=5, padx=5)

boton_iniciar = tk.Button(frame_filtros, text="Iniciar Captura", command=iniciar_captura)
boton_iniciar.grid(row=0, column=6, padx=10)

texto = tk.Text(ventana, wrap=tk.WORD, bg="black", fg="lime", font=("Consolas", 10))
texto.pack(expand=True, fill=tk.BOTH, padx=10, pady=5)

actualizar_interfaz()
ventana.mainloop()
