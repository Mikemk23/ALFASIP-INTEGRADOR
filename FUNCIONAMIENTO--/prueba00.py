from scapy.all import sniff, Raw
import psutil
import tkinter as tk
from tkinter import ttk
import threading
from datetime import datetime
import ipaddress
import socket
import struct

# ---------------------- FUNCIONES ----------------------

def obtener_interfaces_legibles():
    interfaces_legibles = []
    info_interfaces = psutil.net_if_addrs()
    for nombre_real, direcciones in info_interfaces.items():
        ip = "sin IP"
        for dir in direcciones:
            if dir.family.name == 'AF_INET':
                ip = dir.address
        interfaces_legibles.append((f"{nombre_real} ({ip})", nombre_real))
    return interfaces_legibles

def obtener_red_subnet(interfaz_real):
    info_interfaces = psutil.net_if_addrs()
    if interfaz_real not in info_interfaces:
        return None
    for addr in info_interfaces[interfaz_real]:
        if addr.family.name == 'AF_INET':
            ip = addr.address
            netmask = addr.netmask
            if ip and netmask:
                red = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
                return str(red)
    return None

PUERTOS_SERVICIOS = {
    21: "FTP", 22: "SSH", 53: "DNS", 80: "HTTP", 443: "HTTPS", 3306: "MySQL",
    139: "NetBIOS", 445: "Samba", 123: "NTP", 25: "SMTP", 110: "POP3", 143: "IMAP"
}

mi_hostname = socket.gethostname()

def resolver_dns(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except:
        return None

def extraer_sni_tls(pkt):
    try:
        if not pkt.haslayer(Raw):
            return None
        data = pkt[Raw].load
        if data[0] == 0x16 and data[5] == 0x01:  # TLS Handshake / ClientHello
            sni_start = data.find(b"\x00\x00")
            if sni_start != -1:
                hostname_start = sni_start + 5
                hostname_len = struct.unpack(">H", data[hostname_start:hostname_start+2])[0]
                return data[hostname_start+2:hostname_start+2+hostname_len].decode(errors="ignore")
    except:
        return None
    return None

def es_ip_privada(ip):
    try:
        return ipaddress.ip_address(ip).is_private
    except:
        return False

def mostrar_paquete(pkt):
    if not pkt.haslayer("IP"):
        return

    ip_origen = pkt["IP"].src
    ip_destino = pkt["IP"].dst

    # 🔹 Ignorar tráfico interno (privado → privado)
    if es_ip_privada(ip_origen) and es_ip_privada(ip_destino):
        return

    protocolo = pkt.lastlayer().name
    puerto = None
    servicio = "Desconocido"
    detalle = ""

    if pkt.haslayer("TCP"):
        puerto = pkt["TCP"].dport
    elif pkt.haslayer("UDP"):
        puerto = pkt["UDP"].dport
    elif pkt.haslayer("ICMP"):
        servicio = "ICMP"
        detalle = "Ping"

    if puerto:
        servicio = PUERTOS_SERVICIOS.get(puerto, "Desconocido")

    # Resolver dominio por DNS inversa
    dominio = resolver_dns(ip_destino)

    # 🔹 Ignorar si el dominio es el de mi propio host
    if dominio and dominio.lower() == mi_hostname.lower():
        return

    # Extraer dominio HTTP
    if pkt.haslayer(Raw) and servicio == "HTTP":
        carga = pkt[Raw].load.decode(errors="ignore")
        if "Host:" in carga:
            dominio_http = carga.split("Host:")[1].split("\r\n")[0].strip()
            if dominio_http:
                dominio = dominio_http

    # Extraer dominio HTTPS por SNI
    if servicio == "HTTPS":
        sni = extraer_sni_tls(pkt)
        if sni:
            dominio = sni

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    resumen = f"""
───────────────
🕒 Fecha/Hora: {timestamp}
📡 Protocolo:  {protocolo}
🔌 Puerto:     {puerto}
⚙️ Servicio:  {servicio}
📥 Origen:     {ip_origen}
📤 Destino:    {ip_destino}
🌐 Dominio:    {dominio or 'No resuelto'}
📘 Acción:     {detalle or servicio}
───────────────
"""

    try:
        text_salida.insert(tk.END, resumen)
        text_salida.see(tk.END)
    except:
        pass

# ---------------------- CAPTURA ----------------------

captura_activa = False
hilo_captura = None

def capturar_paquetes_filtro(interfaz, filtro):
    global captura_activa
    try:
        sniff(prn=mostrar_paquete, store=False, iface=interfaz, filter=filtro, promisc=True, stop_filter=lambda x: not captura_activa)
    except Exception as e:
        text_salida.insert(tk.END, f"Error al capturar: {e}\n")
        text_salida.see(tk.END)

def iniciar_captura():
    global captura_activa, hilo_captura

    if captura_activa:
        return

    captura_activa = True
    interfaz_seleccionada_legible = interfaz_var.get()

    for nombre_legible, nombre_real in interfaces_legibles:
        if nombre_legible == interfaz_seleccionada_legible:
            interfaz_seleccionada = nombre_real
            break
    else:
        text_salida.insert(tk.END, "No se encontró la interfaz seleccionada.\n")
        return

    red_subnet = obtener_red_subnet(interfaz_seleccionada)
    if not red_subnet:
        text_salida.insert(tk.END, f"No se pudo obtener la red para la interfaz {interfaz_seleccionada}\n")
        return

    filtro = f"net {red_subnet}"
    text_salida.insert(tk.END, f"Capturando paquetes en la red {red_subnet} de la interfaz {interfaz_seleccionada}\n")

    hilo_captura = threading.Thread(target=capturar_paquetes_filtro, args=(interfaz_seleccionada, filtro))
    hilo_captura.daemon = True
    hilo_captura.start()
    estado_var.set("Capturando...")

def detener_captura():
    global captura_activa
    captura_activa = False
    estado_var.set("Captura detenida.")

# ---------------------- INTERFAZ TKINTER ----------------------

ventana = tk.Tk()
ventana.title("Monitor de Red")

frame_superior = tk.Frame(ventana)
frame_superior.pack(pady=10)

tk.Label(frame_superior, text="Selecciona interfaz:").grid(row=0, column=0, padx=5)

interfaces_legibles = obtener_interfaces_legibles()
interfaz_var = tk.StringVar()
opciones_legibles = [i[0] for i in interfaces_legibles]
interfaz_menu = ttk.OptionMenu(frame_superior, interfaz_var, opciones_legibles[0], *opciones_legibles)
interfaz_menu.grid(row=0, column=1, padx=5)

btn_iniciar = tk.Button(frame_superior, text="Iniciar Captura", command=iniciar_captura)
btn_iniciar.grid(row=0, column=2, padx=5)

btn_detener = tk.Button(frame_superior, text="Detener Captura", command=detener_captura)
btn_detener.grid(row=0, column=3, padx=5)

estado_var = tk.StringVar(value="Esperando...")
estado_label = tk.Label(ventana, textvariable=estado_var, fg="blue")
estado_label.pack()

text_salida = tk.Text(ventana, height=25, width=110, bg="black", fg="white", font=("Consolas", 15))
text_salida.pack(padx=10, pady=10)

ventana.mainloop()
