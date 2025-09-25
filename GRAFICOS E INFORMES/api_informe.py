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

@app.route("/api/paquetes/hoy", methods=["GET"])
def contar_paquetes_hoy():
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        fecha_actual = datetime.now().strftime("%Y-%m-%d")
        consulta = """
            SELECT COUNT(*) FROM paquetes
            WHERE DATE(timestamp) = %s
        """
        cursor.execute(consulta, (fecha_actual,))
        resultado = cursor.fetchone()

        total_paquetes = resultado[0] if resultado else 0
        return jsonify({"fecha": fecha_actual, "total_paquetes": total_paquetes})

    except mysql.connector.Error as error:
        return jsonify({"error": str(error)}), 500
    finally:
        if conexion.is_connected():
            cursor.close()
            conexion.close()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
