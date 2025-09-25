import tkinter as tk
from tkinter import messagebox, scrolledtext
import nmap
import datetime
import threading

# Traducción del tipo de dispositivo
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

# Función principal de escaneo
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
                texto_salida.insert(tk.END, f"=============================\n")
                texto_salida.insert(tk.END, f"📡 Host: {host}\n")
                nombre = scanner[host].hostname()
                if nombre:
                    texto_salida.insert(tk.END, f"🔠 Nombre de host: {nombre}\n")
                estado = scanner[host].state()
                texto_salida.insert(tk.END, f"🔌 Estado: {estado}\n")

                # Sistema operativo y tipo
                if 'osmatch' in scanner[host] and scanner[host]['osmatch']:
                    mejor_ajuste = scanner[host]['osmatch'][0]
                    os_nombre = mejor_ajuste.get('name', 'Desconocido')
                    os_precision = mejor_ajuste.get('accuracy', '?')
                    texto_salida.insert(tk.END, f"💻 Sistema operativo: {os_nombre} (precisión: {os_precision}%)\n")

                    if 'osclass' in mejor_ajuste and mejor_ajuste['osclass']:
                        clase = mejor_ajuste['osclass'][0]
                        tipo = clase.get('type', 'N/A')
                        familia = clase.get('osfamily', 'N/A')
                        gen = clase.get('osgen', 'N/A')
                        dispositivo = clasificar_dispositivo(tipo)
                        texto_salida.insert(tk.END, f"   ↪ Tipo: {tipo}, Familia: {familia}, Generación: {gen}\n")
                        texto_salida.insert(tk.END, f"🔎 Clasificación del dispositivo: {dispositivo}\n")
                    else:
                        texto_salida.insert(tk.END, f"🔎 Clasificación del dispositivo: Desconocido\n")
                else:
                    texto_salida.insert(tk.END, f"💻 Sistema operativo: No detectado\n")
                    texto_salida.insert(tk.END, f"🔎 Clasificación del dispositivo: Desconocido\n")

                # Puertos
                if 'tcp' in scanner[host]:
                    texto_salida.insert(tk.END, f"🛠 Puertos:\n")
                    for puerto in scanner[host]['tcp']:
                        puerto_info = scanner[host]['tcp'][puerto]
                        texto_salida.insert(
                            tk.END,
                            f"  - Puerto {puerto} ({puerto_info['name']}): {puerto_info['state']}, {puerto_info['version'] if puerto_info.get('version') else 'versión desconocida'}\n"
                        )

                texto_salida.insert(tk.END, f"\n")

        except Exception as e:
            texto_salida.insert(tk.END, f"❌ Error: {str(e)}\n")

    threading.Thread(target=escaneo).start()

# --- Interfaz Gráfica ---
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
