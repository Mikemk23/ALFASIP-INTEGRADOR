from flask import Flask, request, jsonify
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

def guardar_dispositivo_mysql(data):
    try:
        conexion = mysql.connector.connect(
            host='localhost',
            database='red_monitor',
            user='root',        # ← Cambia
            password=''  # ← Cambia
        )
        if conexion.is_connected():
            cursor = conexion.cursor()
            query = """
                INSERT INTO dispositivos (
                    fecha, ip, hostname, estado, sistema_operativo, tipo_dispositivo, puertos
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            valores = (
                data['fecha'],
                data['ip'],
                data['hostname'],
                data['estado'],
                data['sistema_operativo'],
                data['tipo_dispositivo'],
                data['puertos']
            )
            cursor.execute(query, valores)
            conexion.commit()
            cursor.close()
    except Error as e:
        print("❌ Error al insertar en MySQL:", e)
    finally:
        if conexion.is_connected():
            conexion.close()

@app.route('/api/dispositivo', methods=['POST'])
def recibir_dispositivo():
    data = request.get_json()
    if data:
        guardar_dispositivo_mysql(data)
        return jsonify({"mensaje": "✅ Dispositivo guardado"}), 201
    return jsonify({"error": "❗ Datos inválidos"}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5002)
