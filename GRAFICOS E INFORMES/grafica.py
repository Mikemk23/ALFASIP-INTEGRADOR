import requests
import matplotlib.pyplot as plt
import math

# URL de tu API Flask
url = "http://localhost:5003/api/paquetes/ultimos3dias"

try:
    # Petición a la API
    respuesta = requests.get(url)
    datos = respuesta.json()

    # Validar respuesta
    if "error" in datos:
        print("❌ Error en la API:", datos["error"])
    else:
        # Etiquetas y valores
        etiquetas = ["Antier", "Ayer", "Hoy"]
        valores = [datos["antier"], datos["ayer"], datos["hoy"]]

        # Definir el máximo valor del eje Y
        max_valor = max(valores)
        limite_superior = max(300, math.ceil(max_valor / 100) * 100)  # Mínimo 300

        # Crear gráfica
        plt.figure(figsize=(8, 5))
        plt.bar(etiquetas, valores, color='seagreen')
        plt.title("Total de paquetes (últimos 3 días)")
        plt.xlabel("Día")
        plt.ylabel("Cantidad de paquetes")
        plt.ylim(200, limite_superior)  # Escala Y personalizada
        plt.yticks(range(200, limite_superior + 100, 100))  # Saltos de 100
        plt.grid(axis='y', linestyle='--', alpha=0.4)
        plt.tight_layout()

        # Mostrar gráfica
        plt.show()

except requests.exceptions.RequestException as e:
    print("❌ Error de conexión:", e)
