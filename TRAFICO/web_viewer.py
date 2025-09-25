from flask import Flask, render_template
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

def obtener_paquetes():
    try:
        conexion = mysql.connector.connect(
            host='localhost',
            database='red_monitor',
            user='root',        
            password=''  
        )

        if conexion.is_connected():
            cursor = conexion.cursor(dictionary=True)
            cursor.execute("SELECT * FROM paquetes ORDER BY id DESC LIMIT 100")
            resultados = cursor.fetchall()
            cursor.close()
            return resultados
    except Error as e:
        print("❌ Error al consultar:", e)
        return []
    finally:
        if conexion.is_connected():
            conexion.close()

@app.route('/')
def index():
    paquetes = obtener_paquetes()
    return render_template('tabla.html', paquetes=paquetes)

if __name__ == '__main__':
    app.run(debug=True, port=5001)
