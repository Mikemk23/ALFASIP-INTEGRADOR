import threading
import tkinter as tk
import time
from scapy.all import sniff, conf, TCP, UDP, ICMP, DNS, DNSQR, Raw
from datetime import datetime
from scapy.layers.http import HTTPRequest
from scapy.layers.tls.all import TLSClientHello

conf.L3socket

paquetes = []
filtro_activo = ""

def procesar_paquete(pkt):
    if pkt.haslayer("IP"):
        ip_origen = pkt["IP"].src
        ip_destino = pkt["IP"].dst
        protocolo = "IP"
        descripcion = "Tráfico desconocido"
        detalle = ""
        destino_mostrado = ip_destino
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # DNS
        if pkt.haslayer(UDP) and (pkt[UDP].sport == 53 or pkt[UDP].dport == 53):
            protocolo = "DNS"
            if pkt.haslayer(DNS) and pkt[DNS].qd is not None:
                nombre = pkt[DNS].qd.qname.decode()
                descripcion = f"🔍 Consulta DNS a {nombre}"
                destino_mostrado = nombre
                detalle = f"{ip_origen} → Servidor DNS"

        # HTTP
        elif pkt.haslayer(TCP) and (pkt[TCP].dport == 80 or pkt[TCP].sport == 80):
            protocolo = "HTTP"
            payload = bytes(pkt[TCP].payload)
            try:
                contenido = payload.decode("utf-8", errors="ignore")
                host = ""
                path = "/"
                if "Host:" in contenido:
                    for line in contenido.split("\r\n"):
                        if line.startswith("Host:"):
                            host = line.split("Host:")[1].strip()
                        elif line.startswith("GET"):
                            path = line.split(" ")[1]
                if host:
                    descripcion = f"🌐 Navega a http://{host}{path}"
                    destino_mostrado = host
                else:
                    descripcion = "🌐 Tráfico HTTP"
                detalle = f"{ip_origen}:{pkt[TCP].sport} → {ip_destino}:{pkt[TCP].dport}"
            except Exception:
                descripcion = "🌐 Tráfico HTTP"

        # HTTPS con SNI
        elif pkt.haslayer(TCP) and (pkt[TCP].dport == 443 or pkt[TCP].sport == 443):
            protocolo = "HTTPS"
            try:
                if pkt.haslayer(TLSClientHello):
                    server_name = pkt[TLSClientHello].ext_servername.decode()
                    descripcion = f"🔐 Navegación segura a {server_name}"
                    destino_mostrado = server_name
                else:
                    descripcion = "🔐 Navegación segura (dominio no visible)"
            except Exception:
                descripcion = "🔐 Navegación segura"
            detalle = f"{ip_origen}:{pkt[TCP].sport} → {ip_destino}:{pkt[TCP].dport}"

        # TCP/UDP genéricos
        elif pkt.haslayer(TCP) or pkt.haslayer(UDP):
            l4 = pkt[TCP] if pkt.haslayer(TCP) else pkt[UDP]
            protocolo = "TCP" if pkt.haslayer(TCP) else "UDP"
            detalle = f"{ip_origen}:{l4.sport} → {ip_destino}:{l4.dport}"
            descripcion = f"📩 Comunicación {protocolo}"

        # ICMP
        elif pkt.haslayer(ICMP):
            protocolo = "ICMP"
            tipo = pkt[ICMP].type
            icmp_desc = {
                8: "📶 Ping (solicitud)",
                0: "📶 Ping (respuesta)",
                3: "⛔ Destino inaccesible",
                11: "🕓 TTL excedido"
            }.get(tipo, f"ICMP tipo {tipo}")
            descripcion = icmp_desc
            detalle = f"{ip_origen} → {ip_destino}"

        resumen = f"""
───────────────────
🕒 Fecha/Hora: {timestamp}
📡 Protocolo:  {protocolo}
📥 Origen:     {ip_origen}
📤 Destino:    {destino_mostrado}
🌐 Conexión:   {detalle}
📘 Acción:     {descripcion}
───────────────────
"""
    else:
        resumen = "[❗] Paquete sin IP, ignorado."

    paquetes.append(resumen.strip())
    if len(paquetes) > 10:
        paquetes.pop(0)
    time.sleep(1)

def construir_filtro(red, puertos, protocolos):
    partes = []
    if red:
        partes.append(f"net {red}")
    if puertos:
        puertos_lista = [p.strip() for p in puertos.split(",") if p.strip().isdigit()]
        if puertos_lista:
            ports_expr = " or ".join(f"port {p}" for p in puertos_lista)
            partes.append(f"({ports_expr})")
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
