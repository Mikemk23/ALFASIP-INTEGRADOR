from flask import Flask, render_template
import mysql.connector

app = Flask(__name__)

def obtener_dispositivos():
    try:
        conexion = mysql.connector.connect(
            host='localhost',
            database='red_monitor',
            user='root',
            password=''
        )
        if conexion.is_connected():
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT * FROM dispositivos ORDER BY id DESC LIMIT 100")
            return cursor.fetchall()
    except Exception as e:
        print("❌ Error al consultar:", e)
        return []
    finally:
        if conexion.is_connected():
            conexion.close()

@app.route('/')
def index():
    dispositivos = obtener_dispositivos()
    return render_template('devices.html', dispositivos=dispositivos)

if __name__ == '__main__':
    app.run(debug=True, port=5003)
