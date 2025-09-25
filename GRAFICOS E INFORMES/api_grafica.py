from flask import Flask, jsonify
import mysql.connector
from datetime import datetime, timedelta

app = Flask(__name__)

def obtener_conexion():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="red_monitor"
    )

@app.route("/api/paquetes/ultimos3dias", methods=["GET"])
def paquetes_ultimos_3_dias():
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        # Fechas de antier, ayer y hoy
        fecha_hoy = datetime.now().date()
        fecha_ayer = fecha_hoy - timedelta(days=1)
        fecha_antier = fecha_hoy - timedelta(days=2)

        consulta = """
            SELECT DATE(timestamp) as fecha, COUNT(*) as total
            FROM paquetes
            WHERE DATE(timestamp) IN (%s, %s, %s)
            GROUP BY fecha
        """
        cursor.execute(consulta, (fecha_antier, fecha_ayer, fecha_hoy))
        resultados = cursor.fetchall()

        datos = {
            "antier": 0,
            "ayer": 0,
            "hoy": 0
        }

        for fila in resultados:
            fecha, total = fila
            if fecha == fecha_antier:
                datos["antier"] = total
            elif fecha == fecha_ayer:
                datos["ayer"] = total
            elif fecha == fecha_hoy:
                datos["hoy"] = total

        return jsonify(datos)

    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if conexion.is_connected():
            cursor.close()
            conexion.close()

if __name__ == "__main__":
    app.run(debug=True, port=5003)

