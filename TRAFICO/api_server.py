from flask import Flask, request, jsonify
import mysql.connector
from mysql.connector import Error
from threading import Thread
from queue import Queue

app = Flask(__name__)
cola_guardado = Queue()

def guardar_paquete_mysql(data):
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
        if conexion.is_connected():
            conexion.close()

def procesar_guardado():
    while True:
        data = cola_guardado.get()
        if data is None:
            break
        guardar_paquete_mysql(data)

# Inicia el hilo en segundo plano
hilo_guardado = Thread(target=procesar_guardado, daemon=True)
hilo_guardado.start()

@app.route('/api/paquete', methods=['POST'])
def recibir_paquete():
    data = request.get_json()
    if data:
        cola_guardado.put(data)
        return jsonify({"mensaje": "✅ Paquete recibido"}), 201
    return jsonify({"error": "❗ Datos inválidos"}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)
