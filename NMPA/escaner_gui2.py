import tkinter as tk
from tkinter import messagebox, scrolledtext
import nmap
import datetime
import threading
import requests

def clasificar_dispositivo(tipo):
    tipo = tipo.lower()
    if "general" in tipo:
        return "PC o Servidor"
    elif "router" in tipo:
        return "Router"
    elif "switch" in tipo:
        return "Switch"
    elif "firewall" in tipo:
        return "Firewall"
    elif "wap" in tipo or "access point" in tipo:
        return "Punto de Acceso"
    elif "phone" in tipo or "mobile" in tipo or "handheld" in tipo:
        return "Móvil"
    elif "printer" in tipo:
        return "Impresora"
    else:
        return "Desconocido"

def escanear_red():
    texto_salida.delete('1.0', tk.END)
    red = entrada_red.get().strip()
    if not red:
        messagebox.showwarning("⚠️ Debes ingresar una IP o red, como 192.168.1.0/24 ⚠️")
        return

    def escaneo():
        try:
            scanner = nmap.PortScanner()
            fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            texto_salida.insert(tk.END, f"📅 Búsqueda realizada: {fecha}\n\n")
            texto_salida.insert(tk.END, f"🔍 Escaneando red: {red}...\n\n")
            scanner.scan(hosts=red, arguments='-O -sV --osscan-guess')

            for host in scanner.all_hosts():
                hostname = scanner[host].hostname()
                estado = scanner[host].state()

                sistema_operativo = "No detectado"
                tipo_dispositivo = "Desconocido"
                puertos = ""

                if 'osmatch' in scanner[host] and scanner[host]['osmatch']:
                    mejor_ajuste = scanner[host]['osmatch'][0]
                    sistema_operativo = mejor_ajuste.get('name', 'Desconocido')
                    if 'osclass' in mejor_ajuste and mejor_ajuste['osclass']:
                        clase = mejor_ajuste['osclass'][0]
                        tipo_dispositivo = clasificar_dispositivo(clase.get('type', ''))

                if 'tcp' in scanner[host]:
                    lista_puertos = []
                    for puerto in scanner[host]['tcp']:
                        info = scanner[host]['tcp'][puerto]
                        version = info.get('version', 'N/A')
                        lista_puertos.append(f"{puerto}/{info['name']} ({info['state']}, {version})")
                    puertos = "; ".join(lista_puertos)

                # Mostrar en GUI
                texto_salida.insert(tk.END, f"=============================\n")
                texto_salida.insert(tk.END, f"📡 Host: {host}\n")
                texto_salida.insert(tk.END, f"🔠 Hostname: {hostname or 'No disponible'}\n")
                texto_salida.insert(tk.END, f"🔌 Estado: {estado}\n")
                texto_salida.insert(tk.END, f"💻 SO: {sistema_operativo}\n")
                texto_salida.insert(tk.END, f"🔎 Tipo: {tipo_dispositivo}\n")
                texto_salida.insert(tk.END, f"🛠 Puertos:\n{puertos}\n\n")

                # Enviar a API
                datos = {
                    "fecha": fecha,
                    "ip": host,
                    "hostname": hostname or "No disponible",
                    "estado": estado,
                    "sistema_operativo": sistema_operativo,
                    "tipo_dispositivo": tipo_dispositivo,
                    "puertos": puertos
                }
                try:
                    requests.post("http://localhost:5002/api/dispositivo", json=datos, timeout=1)
                except Exception:
                    texto_salida.insert(tk.END, "[!] No se pudo conectar a la API\n\n")

        except Exception as e:
            texto_salida.insert(tk.END, f"❌ Error: {str(e)}\n")

    threading.Thread(target=escaneo).start()

# --- GUI ---
ventana = tk.Tk()
ventana.title("Escáner de Dispositivos en Red")
ventana.geometry("800x550")

tk.Label(ventana, text="Ingresa la red o IP (ej. 192.168.1.0/24):").pack(pady=5)
entrada_red = tk.Entry(ventana, width=50)
entrada_red.pack(pady=5)

btn_buscar = tk.Button(ventana, text="🔍 Buscar dispositivos", command=escanear_red)
btn_buscar.pack(pady=10)

texto_salida = scrolledtext.ScrolledText(ventana, width=95, height=25)
texto_salida.pack(padx=10, pady=10)

ventana.mainloop()
