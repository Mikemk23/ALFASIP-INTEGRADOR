import mysql.connector
from mysql.connector import Error

def conectar_base_datos():
    try:
        conexion = mysql.connector.connect(
            host='192.168.11.208',       
            port=3306,              
            user='admin',      
            password='',  
            database='servidor'  
        )

        if conexion.is_connected():
            print("✅ Conexión exitosa a la base de datos")
            return conexion

    except Error as e:
        print(f"❌ Error al conectar a la base de datos: {e}")
        return None

    # No cierres la conexión aquí si vas a usarla más adelante

# Ejemplo de uso
if __name__ == "__main__":
    conexion = conectar_base_datos()
    if conexion:
        # Puedes hacer consultas aquí
        cursor = conexion.cursor()
        cursor.execute("SHOW TABLES;")
        tablas = cursor.fetchall()
        print("📂 Tablas en la base de datos:", tablas)
        cursor.close()
        conexion.close()
