import tkinter as tk
from tkinter import messagebox
from fpdf import FPDF
from datetime import datetime
import requests

def generar_pdf():
    try:
        fecha_actual = datetime.now().strftime("%d/%m/%Y")

        # 1. API para total de paquetes del día
        try:
            r1 = requests.get("http://localhost:5000/api/paquetes/hoy")
            total_paquetes = r1.json().get("total_paquetes", "No disponible")
        except:
            total_paquetes = "Error al obtener datos"

        # 2. API para protocolos más usados
        try:
            r2 = requests.get("http://localhost:5001/api/protocolos/mas-usados")
            protocolos = r2.json().get("protocolos_mas_usados", [])
            servicios = []
            for i in range(3):
                if i < len(protocolos):
                    serv = protocolos[i]
                    servicios.append(f"Servicio {i+1}: {serv['servicio']} ({serv['cantidad']})")
                else:
                    servicios.append(f"Servicio {i+1}: ---")
        except:
            servicios = ["Servicio 1: Error", "Servicio 2: Error", "Servicio 3: Error"]

        # 3. API para IPs con más tráfico
        try:
            r3 = requests.get("http://localhost:5002/api/ips/mas-trafico")
            ips = r3.json().get("ips_mas_trafico", [])
            direcciones = []
            for i in range(3):
                if i < len(ips):
                    ip_info = ips[i]
                    direcciones.append(f"* {ip_info['ip']} ({ip_info['cantidad']} paquetes)")
                else:
                    direcciones.append("* ---")
        except:
            direcciones = ["* Error", "* Error", "* Error"]

        # Generar PDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, "INFORME DIARIO DE TRÁFICO DE RED", ln=True, align="C")

        pdf.set_font("Arial", "", 12)
        pdf.ln(10)
        pdf.cell(0, 10, f"Fecha del reporte: {fecha_actual}", ln=True)
        pdf.cell(0, 10, "Nombre del responsable: Administrador", ln=True)
        pdf.cell(0, 10, f"Paquetes generados del tráfico: {total_paquetes}", ln=True)

        pdf.ln(5)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 10, "Servicios más utilizados del tráfico:", ln=True)
        pdf.set_font("Arial", "", 12)
        for s in servicios:
            pdf.cell(0, 10, f"> {s}", ln=True)

        pdf.ln(5)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 10, "Direcciones que generaron más tráfico:", ln=True)
        pdf.set_font("Arial", "", 12)
        for d in direcciones:
            pdf.cell(0, 10, d, ln=True)

        nombre_archivo = "informe_trafico_diario.pdf"
        pdf.output(nombre_archivo)
        messagebox.showinfo("✅ PDF generado", f"El informe se guardó como '{nombre_archivo}'")

    except Exception as e:
        messagebox.showerror("❌ Error", f"No se pudo generar el PDF:\n{e}")

# Interfaz gráfica
ventana = tk.Tk()
ventana.title("Generador de Informe de Tráfico")
ventana.geometry("350x180")

boton_generar = tk.Button(ventana, text="Generar Informe Diario", command=generar_pdf)
boton_generar.pack(pady=40)

ventana.mainloop()
