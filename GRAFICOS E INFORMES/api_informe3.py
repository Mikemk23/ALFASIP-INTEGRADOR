from flask import Flask, jsonify
import mysql.connector
from datetime import datetime

app = Flask(__name__)

def obtener_conexion():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="red_monitor"
    )

@app.route("/api/ips/mas-trafico", methods=["GET"])
def ips_mas_trafico():
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        fecha_actual = datetime.now().strftime("%Y-%m-%d")
        consulta = """
            SELECT origen, COUNT(*) AS total
            FROM paquetes
            WHERE DATE(timestamp) = %s
              AND origen LIKE '192.168.11.%'
            GROUP BY origen
            ORDER BY total DESC
            LIMIT 3
        """
        cursor.execute(consulta, (fecha_actual,))
        resultados = cursor.fetchall()

        ips = [{"ip": row[0], "cantidad": row[1]} for row in resultados]

        return jsonify({"fecha": fecha_actual, "ips_mas_trafico": ips})

    except mysql.connector.Error as error:
        return jsonify({"error": str(error)}), 500
    finally:
        if conexion.is_connected():
            cursor.close()
            conexion.close()

if __name__ == "__main__":
    app.run(debug=True, port=5002)
