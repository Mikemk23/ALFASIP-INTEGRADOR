from scapy.all import sniff
import psutil
import tkinter as tk
from tkinter import ttk
import threading
from datetime import datetime
import ipaddress
import mysql.connector
from mysql.connector import Error
from queue import Queue

# ---------------------- VARIABLES GLOBALES ----------------------

captura_activa = False
hilo_captura = None
contador_paquetes = 0  # Contador de paquetes para la GUI
cola_guardado = Queue() # Cola para guardar datos en la base de datos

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
    "FTP": "📁Transferencia de archivos",
    "SSH": "🔐Acceso remoto seguro",
    "DNS": "🔑Resolución de nombres",
    "HTTP": "🌐Navegación web no segura",
    "HTTPS": "🌏Navegación web segura",
    "MySQL": "👨‍💻Gestión de bases de datos",
    "NetBIOS": "✔️Comunicación en red Windows",
    "Samba": "🗃️Compartición de archivos e impresión",
    "NTP": "⌚Sincronización horaria",
    "SMTP": "✉️Envío de correo electrónico",
    "POP3": "✉️Recepción de correo electrónico",
    "IMAP": "✉️Recepción y gestión de correo"
}

# ---------------------- FUNCIONES DE BASE DE DATOS ----------------------

def guardar_paquete_mysql(data):
    """Guarda un paquete en la base de datos MySQL."""
    try:
        conexion = mysql.connector.connect(
            host='localhost',
            database='red_monitor',
            user='root',
            password=''
        )
        if conexion.is_connected():
            cursor = conexion.cursor()
            query = """
                INSERT INTO paquetes (timestamp, protocolo, puerto, servicio, origen, destino, conexion, descripcion)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            valores = (
                data["timestamp"],
                data["protocolo"],
                data["puerto"],
                data["servicio"],
                data["origen"],
                data["destino"],
                data["conexion"],
                data["descripcion"]
            )
            cursor.execute(query, valores)
            conexion.commit()
            cursor.close()
    except Error as e:
        print("❌ Error en MySQL:", e)
    finally:
        if 'conexion' in locals() and conexion.is_connected():
            conexion.close()

def procesar_guardado():
    """Hilo en segundo plano para procesar la cola de guardado."""
    while True:
        data = cola_guardado.get()
        if data is None:
            break
        guardar_paquete_mysql(data)
        cola_guardado.task_done()

# ---------------------- FUNCIONES DE CAPTURA Y PROCESAMIENTO ----------------------

def obtener_interfaces_legibles():
    """Obtiene una lista de interfaces de red con sus IPs."""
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
    """Obtiene la red y la máscara de subred para una interfaz."""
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

def mostrar_paquete(pkt):
    """Procesa un paquete capturado, lo muestra en la GUI y lo guarda en la cola."""
    global contador_paquetes
    if not pkt.haslayer("IP"):
        return

    contador_paquetes += 1  # Incrementa en cada paquete capturado

    ip_origen = pkt["IP"].src
    ip_destino = pkt["IP"].dst

    # Protocolo limpio
    if pkt.haslayer("ICMP"):
        protocolo = "ICMP"
    elif pkt.haslayer("TCP"):
        protocolo = "TCP"
    elif pkt.haslayer("UDP"):
        protocolo = "UDP"
    else:
        protocolo = "⚠️Desconocido"

    puerto = None
    servicio = "⚠️Desconocido"
    descripcion = ""

    if protocolo == "TCP":
        puerto = pkt["TCP"].dport
    elif protocolo == "UDP":
        puerto = pkt["UDP"].dport
    elif protocolo == "ICMP":
        servicio = "ICMP"
        descripcion = "🛜Ping"

    if puerto is not None:
        servicio = PUERTOS_SERVICIOS.get(puerto, "⚠️Desconocido")

    puerto_texto = puerto if puerto is not None else "No reconocido"

    descripcion = descripcion if descripcion else ACCIONES_SERVICIOS.get(servicio, servicio)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Datos para guardar en la base de datos
    datos_paquete = {
        "timestamp": timestamp,
        "protocolo": protocolo,
        "puerto": puerto_texto,
        "servicio": servicio,
        "origen": ip_origen,
        "destino": ip_destino,
        "conexion": f"{ip_origen} -> {ip_destino}",
        "descripcion": descripcion
    }
    
    # Agregar a la cola para guardar en la base de datos
    cola_guardado.put(datos_paquete)

    # Resumen para la GUI
    resumen_gui = f"""
───────────────
📦 Número de paquete: {contador_paquetes}
🕒 Fecha/Hora: {timestamp}
📡 Protocolo:  {protocolo}
🔌 Puerto:     {puerto_texto}
⚙️ Servicio:   {servicio}
📥 Origen:     {ip_origen}
📤 Destino:    {ip_destino}
🌐 Conexión:   {ip_origen} → {ip_destino}
📘 Acción:     {descripcion}
───────────────
"""
    try:
        text_salida.insert(tk.END, resumen_gui)
        text_salida.see(tk.END)
    except:
        pass

def capturar_paquetes_filtro(interfaz, filtro):
    """Inicia la captura de paquetes con un filtro específico."""
    global captura_activa
    try:
        sniff(prn=mostrar_paquete, store=False, iface=interfaz, filter=filtro, promisc=True, stop_filter=lambda x: not captura_activa)
    except Exception as e:
        text_salida.insert(tk.END, f"Error al capturar: {e}\n")
        text_salida.see(tk.END)

def iniciar_captura():
    """Inicia la captura en un nuevo hilo."""
    global captura_activa, hilo_captura, contador_paquetes

    if captura_activa:
        return

    text_salida.delete("1.0", tk.END)  # Limpiar la pantalla al iniciar nueva captura
    contador_paquetes = 0  # Reiniciar contador al iniciar nueva captura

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


def toggle_captura():
    """Detiene o reanuda la captura."""
    global captura_activa, hilo_captura

    if captura_activa:
        # Detener captura
        captura_activa = False
        btn_detener.config(text="Reanudar Captura")
        estado_var.set("Captura pausada.")
    else:
        # Reanudar captura
        captura_activa = True
        btn_detener.config(text="Detener Captura")
        estado_var.set("Capturando...")

        if not hilo_captura or not hilo_captura.is_alive():
            iniciar_captura()

# ---------------------- INTERFAZ TKINTER ----------------------

ventana = tk.Tk()
ventana.title("Monitor de Red")

frame_superior = tk.Frame(ventana)
frame_superior.pack(pady=10)

tk.Label(frame_superior, text="Selecciona interfaz:").grid(row=0, column=0, padx=5)

interfaces_legibles = obtener_interfaces_legibles()
interfaz_var = tk.StringVar()
opciones_legibles = [i[0] for i in interfaces_legibles]
if opciones_legibles:
    interfaz_var.set(opciones_legibles[0])
interfaz_menu = ttk.OptionMenu(frame_superior, interfaz_var, interfaz_var.get(), *opciones_legibles)
interfaz_menu.grid(row=0, column=1, padx=5)

btn_iniciar = tk.Button(frame_superior, text="Iniciar Captura", command=iniciar_captura)
btn_iniciar.grid(row=0, column=2, padx=5)

btn_detener = tk.Button(frame_superior, text="Detener Captura", command=toggle_captura)
btn_detener.grid(row=0, column=3, padx=5)

estado_var = tk.StringVar(value="Esperando...")
estado_label = tk.Label(ventana, textvariable=estado_var, fg="blue")
estado_label.pack()

frame_text = tk.Frame(ventana)
frame_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

text_salida = tk.Text(frame_text, bg="black", fg="white", font=("Consolas", 15))
text_salida.grid(row=0, column=0, sticky="nsew")

scrollbar = tk.Scrollbar(frame_text, command=text_salida.yview)
scrollbar.grid(row=0, column=1, sticky="ns")

text_salida.config(yscrollcommand=scrollbar.set)

frame_text.grid_rowconfigure(0, weight=1)
frame_text.grid_columnconfigure(0, weight=1)

# Inicia el hilo en segundo plano para guardar en la base de datos
hilo_guardado = threading.Thread(target=procesar_guardado, daemon=True)
hilo_guardado.start()
    
ventana.mainloop()
