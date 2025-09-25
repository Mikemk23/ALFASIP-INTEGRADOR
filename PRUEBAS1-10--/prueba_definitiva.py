import threading
import tkinter as tk
import time
from scapy.all import sniff, conf
from datetime import datetime

conf.L3socket  # usar capa 3

paquetes = []
filtro_activo = ""

PUERTOS_CONOCIDOS = {
    80: "HTTP (navegación web)",
    443: "HTTPS (navegación segura)",
    53: "DNS (resolución de nombres)",
    21: "FTP (transferencia de archivos)",
    22: "SSH (conexión remota)",
    25: "SMTP (correo saliente)",
    110: "POP3 (correo entrante)",
    143: "IMAP (correo)",
    23: "Telnet (acceso remoto)",
    3306: "MySQL (base de datos)",
    3389: "RDP (escritorio remoto)",
    8080: "HTTP alternativo",
}


def procesar_paquete(pkt):
    if pkt.haslayer("IP"):
        ip_origen = pkt["IP"].src
        ip_destino = pkt["IP"].dst
        protocolo = "IP"
        descripcion = "Tráfico desconocido"
        detalle = ""
        puerto_destino = "-"
        destino_mostrado = ip_destino
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # DNS
        if pkt.haslayer("UDP") and (pkt["UDP"].sport == 53 or pkt["UDP"].dport == 53):
            protocolo = "DNS"
            puerto_destino = pkt["UDP"].dport
            if pkt.haslayer("DNS") and pkt["DNS"].qd is not None:
                nombre = pkt["DNS"].qd.qname.decode()
                descripcion = f"🔍 Consulta DNS a {nombre}"
                destino_mostrado = nombre
            detalle = f"{ip_origen}:{pkt['UDP'].sport} → {ip_destino}:{pkt['UDP'].dport}"

        # HTTP
        elif pkt.haslayer("TCP") and (pkt["TCP"].sport == 80 or pkt["TCP"].dport == 80):
            protocolo = "HTTP"
            puerto_destino = pkt["TCP"].dport
            payload = bytes(pkt["TCP"].payload)
            try:
                contenido = payload.decode("utf-8", errors="ignore")
                if "Host:" in contenido:
                    host_line = [line for line in contenido.split("\r\n") if "Host:" in line]
                    if host_line:
                        host = host_line[0].split("Host:")[1].strip()
                        descripcion = f"🌐 Navega a {host}"
                        destino_mostrado = host
            except:
                descripcion = "🌐 Tráfico HTTP"
            detalle = f"{ip_origen}:{pkt['TCP'].sport} → {ip_destino}:{pkt['TCP'].dport}"

        # HTTPS
        elif pkt.haslayer("TCP") and (pkt["TCP"].sport == 443 or pkt["TCP"].dport == 443):
            protocolo = "HTTPS"
            puerto_destino = pkt["TCP"].dport
            descripcion = "🔐 Navegación segura (dominio no visible)"
            detalle = f"{ip_origen}:{pkt['TCP'].sport} → {ip_destino}:{pkt['TCP'].dport}"

        # Otros TCP / UDP
        elif pkt.haslayer("TCP") or pkt.haslayer("UDP"):
            l4 = pkt["TCP"] if pkt.haslayer("TCP") else pkt["UDP"]
            protocolo = "TCP" if pkt.haslayer("TCP") else "UDP"
            puerto_destino = l4.dport
            detalle = f"{ip_origen}:{l4.sport} → {ip_destino}:{l4.dport}"
            servicio = PUERTOS_CONOCIDOS.get(puerto_destino, f"{protocolo} genérico")
            descripcion = f"📡 Comunicación con puerto {puerto_destino} ({servicio})"

        # ICMP
        elif pkt.haslayer("ICMP"):
            protocolo = "ICMP"
            tipo = pkt["ICMP"].type
            puerto_destino = "ICMP"
            icmp_desc = {
                8: "📶 Ping (solicitud)",
                0: "📶 Ping (respuesta)",
                3: "⛔ Destino inaccesible",
                11: "🕓 TTL excedido"
            }.get(tipo, f"ICMP tipo {tipo}")
            descripcion = icmp_desc
            detalle = f"{ip_origen} → {ip_destino}"

        # Formato del resumen para interfaz
        resumen = f"""
───────────────
🕒 Fecha/Hora: {timestamp}
📡 Protocolo:  {protocolo}
📥 Origen:     {ip_origen}
📤 Destino:    {destino_mostrado}
🔌 Puerto: {puerto_destino}
🌐 Conexión:   {detalle}
📘 Acción:     {descripcion}
───────────────
"""

    else:
        resumen = "[❗] Paquete sin IP, ignorado."

    paquetes.append(resumen.strip())
    if len(paquetes) > 10:
        paquetes.pop(0)

    time.sleep(1)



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
