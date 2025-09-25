import threading
import tkinter as tk
import time
import requests
from scapy.all import sniff, conf
from datetime import datetime

conf.L3socket

paquetes = []
filtro_activo = ""
dns_resoluciones = {}
captura_pausada = False

# ---------------------- PUERTOS Y SERVICIOS ----------------------
PUERTOS_SERVICIOS = {
    21: "FTP",
    22: "SSH",
    53: "DNS",
    80: "HTTP",
    443: "HTTPS",
    3306: "MySQL",
    139: "NetBIOS",
    445: "Samba",
    123: "NTP",
    25: "SMTP",
    110: "POP3",
    143: "IMAP"
}

# ---------------------- ACCIONES POR SERVICIO ----------------------
ACCIONES_SERVICIOS = {
    "FTP": "Transferencia de archivos",
    "SSH": "Acceso remoto seguro",
    "DNS": "Resolución de nombres",
    "HTTP": "Navegación web no segura",
    "HTTPS": "Navegación web segura",
    "MySQL": "Gestión de bases de datos",
    "NetBIOS": "Comunicación en red Windows",
    "Samba": "Compartición de archivos e impresión",
    "NTP": "Sincronización horaria",
    "SMTP": "Envío de correo electrónico",
    "POP3": "Recepción de correo electrónico",
    "IMAP": "Recepción y gestión de correo"
}

# ---------------------- EXTRACCIÓN DE SNI EN TLS ----------------------
def extraer_sni_tls(payload):
    try:
        if payload[0] == 0x16 and payload[1] == 0x03:
            session_id_index = 43
            session_id_len = payload[session_id_index]
            index = session_id_index + 1 + session_id_len
            cipher_suites_len = int.from_bytes(payload[index:index + 2], byteorder='big')
            index += 2 + cipher_suites_len  # Saltar cipher suites
            compression_len = payload[index]
            index += 1 + compression_len

            extensions_len = int.from_bytes(payload[index:index + 2], 'big')
            index += 2
            extensions_end = index + extensions_len

            while index + 4 <= extensions_end:
                ext_type = int.from_bytes(payload[index:index + 2], 'big')
                ext_len = int.from_bytes(payload[index + 2:index + 4], 'big')
                index += 4

                if ext_type == 0:  # SNI extension
                    sni_len = payload[index + 3]
                    sni = payload[index + 4:index + 4 + sni_len].decode()
                    return sni
                index += ext_len
    except Exception:
        pass
    return None

# --------------------------- PROCESAMIENTO ---------------------------
def procesar_paquete(pkt):
    global captura_pausada
    if captura_pausada:
        return

    if pkt.haslayer("IP"):
        ip_origen = pkt["IP"].src
        ip_destino = pkt["IP"].dst
        protocolo = "IP"
        descripcion = "Tráfico desconocido"
        detalle = ""
        destino_mostrado = ip_destino
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # DNS
        if pkt.haslayer("UDP") and (pkt["UDP"].sport == 53 or pkt["UDP"].dport == 53):
            protocolo = "DNS"
            if pkt.haslayer("DNS") and pkt["DNS"].qd is not None:
                nombre = pkt["DNS"].qd.qname.decode(errors="ignore")
                descripcion = f"🔍 Consulta DNS a {nombre}"
                destino_mostrado = nombre
                detalle = f"{ip_origen} → Servidor DNS"
                if pkt.haslayer("DNS") and pkt["DNS"].an is not None:
                    for i in range(pkt["DNS"].ancount):
                        r = pkt["DNS"].an[i]
                        if r.type == 1:
                            dns_resoluciones[r.rdata] = nombre

        # HTTP
        elif pkt.haslayer("TCP") and (pkt["TCP"].dport == 80 or pkt["TCP"].sport == 80):
            protocolo = "HTTP"
            payload = bytes(pkt["TCP"].payload)
            try:
                contenido = payload.decode("utf-8", errors="ignore")
                if "Host:" in contenido:
                    host_line = [line for line in contenido.split("\r\n") if "Host:" in line]
                    if host_line:
                        host = host_line[0].split("Host:")[1].strip()
                        descripcion = f"🌐 Navega a {host}"
                        destino_mostrado = host
            except Exception:
                descripcion = "🌐 Tráfico HTTP"
            detalle = f"{ip_origen}:{pkt['TCP'].sport} → {ip_destino}:{pkt['TCP'].dport}"

        # HTTPS con extracción de SNI
        elif pkt.haslayer("TCP") and (pkt["TCP"].dport == 443 or pkt["TCP"].sport == 443):
            protocolo = "HTTPS"
            dominio = dns_resoluciones.get(ip_destino, None)

            if not dominio:
                sni = extraer_sni_tls(bytes(pkt["TCP"].payload))
                if sni:
                    dominio = sni

            if dominio:
                descripcion = f"🔐 HTTPS con {dominio}"
                destino_mostrado = dominio
            else:
                descripcion = "🔐 Navegación segura (dominio no visible)"
            detalle = f"{ip_origen}:{pkt['TCP'].sport} → {ip_destino}:{pkt['TCP'].dport}"

        # TCP/UDP genérico
        elif pkt.haslayer("TCP") or pkt.haslayer("UDP"):
            l4 = pkt["TCP"] if pkt.haslayer("TCP") else pkt["UDP"]
            protocolo = "TCP" if pkt.haslayer("TCP") else "UDP"
            detalle = f"{ip_origen}:{l4.sport} → {ip_destino}:{l4.dport}"
            descripcion = f"📩 Comunicación {protocolo}"

        # ICMP
        elif pkt.haslayer("ICMP"):
            protocolo = "ICMP"
            tipo = pkt["ICMP"].type
            icmp_desc = {
                8: "📶 Ping (solicitud)",
                0: "📶 Ping (respuesta)",
                3: "⛔ Destino inaccesible",
                11: "🕓 TTL excedido"
            }.get(tipo, f"ICMP tipo {tipo}")
            descripcion = icmp_desc
            detalle = f"{ip_origen} → {ip_destino}"

        # Obtener puertos para mostrar puerto y servicio
        puerto_origen = None
        puerto_destino = None
        if pkt.haslayer("TCP") or pkt.haslayer("UDP"):
            l4 = pkt["TCP"] if pkt.haslayer("TCP") else pkt["UDP"]
            puerto_origen = l4.sport
            puerto_destino = l4.dport

        puerto_usado = puerto_destino or puerto_origen
        servicio = PUERTOS_SERVICIOS.get(puerto_usado, "Desconocido")
        accion = ACCIONES_SERVICIOS.get(servicio, descripcion)

        # Actualizar descripción con acción si se conoce
        if servicio != "Desconocido":
            descripcion = accion

        resumen = f"""
───────────────
🕒 Fecha/Hora: {timestamp}
📡 Protocolo:  {protocolo}
🔌 Puerto:     {puerto_usado}
⚙️ Servicio:  {servicio}
📥 Origen:     {ip_origen}
📤 Destino:    {destino_mostrado}
🌐 Conexión:   {detalle}
📘 Acción:     {descripcion}
───────────────
"""
        # Enviar a API
        datos_para_api = {
            "timestamp": timestamp,
            "protocolo": protocolo,
            "puerto": puerto_usado,
            "servicio": servicio,
            "origen": ip_origen,
            "destino": destino_mostrado,
            "conexion": detalle,
            "descripcion": descripcion
        }
        try:
            requests.post("http://localhost:5000/api/paquete", json=datos_para_api, timeout=1)
        except requests.exceptions.RequestException:
            texto.insert(tk.END, "[!] No se pudo conectar a la API\n")
    else:
        resumen = ""

    paquetes.append(resumen.strip())
    texto.insert(tk.END, resumen + "\n")
    texto.see(tk.END)
    time.sleep(0.5)

# --------------------------- FUNCIONES ---------------------------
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
        texto.insert(tk.END, f"❌ Error en captura: {str(e)}\n")
        texto.see(tk.END)

def iniciar_captura():
    global filtro_activo, captura_pausada
    captura_pausada = False
    red = entrada_red.get().strip()
    puertos = entrada_puertos.get().strip()
    protocolos = entrada_protocolos.get().strip()
    filtro_activo = construir_filtro(red, puertos, protocolos)
    paquetes.clear()
    texto.delete(1.0, tk.END)
    texto.insert(tk.END, f"🔍 Capturando con filtro: {filtro_activo}\n")
    hilo = threading.Thread(target=iniciar_sniffing_con_filtro, daemon=True)
    hilo.start()

def pausar_captura():
    global captura_pausada
    captura_pausada = not captura_pausada
    boton_pausar.config(text="Reanudar" if captura_pausada else "Pausar")

def actualizar_interfaz():
    ventana.after(1000, actualizar_interfaz)

# --------------------------- INTERFAZ ---------------------------
ventana = tk.Tk()
ventana.title("Monitor de Tráfico con Filtros Avanzados")
ventana.geometry("1000x750")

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

boton_pausar = tk.Button(frame_filtros, text="Pausar", command=pausar_captura)
boton_pausar.grid(row=0, column=7, padx=10)

texto_frame = tk.Frame(ventana)
texto_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=5)

scrollbar = tk.Scrollbar(texto_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

texto = tk.Text(texto_frame, wrap=tk.WORD, bg="black", fg="white", font=("Consolas", 10), yscrollcommand=scrollbar.set)
texto.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

scrollbar.config(command=texto.yview)

actualizar_interfaz()
ventana.mainloop()
