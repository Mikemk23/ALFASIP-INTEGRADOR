import tkinter as tk
from tkinter import messagebox
import mysql.connector
from mysql.connector import Error
import hashlib

# Función para conectar a la base de datos
def conectar():
    try:
        conexion = mysql.connector.connect(
            host='localhost',       
            port=3306,              
            user='root',      
            password='',  
            database='prueba'
        )
        if conexion.is_connected():
            return conexion
    except Error as e:
        messagebox.showerror("Error de conexión", str(e))
        return None

# Función para insertar usuario con contraseña (hash sha256)
def insertar_usuario():
    usuario = entrada_usuario.get()
    contrasena = entrada_contrasena.get()

    if not usuario or not contrasena:
        messagebox.showwarning("Campos vacíos", "Por favor ingresa usuario y contraseña.")
        return

    hash_sha256 = hashlib.sha256(contrasena.encode()).hexdigest()

    conexion = conectar()
    if conexion:
        try:
            cursor = conexion.cursor()
            consulta = "INSERT INTO usuarios (usuario, contrasena_hash) VALUES (%s, %s)"
            cursor.execute(consulta, (usuario, hash_sha256))
            conexion.commit()
            cursor.close()
            conexion.close()
            messagebox.showinfo("Éxito", "Usuario registrado correctamente.")
            limpiar_entradas()
        except Error as e:
            messagebox.showerror("Error al insertar", str(e))

# Función para verificar si las credenciales son válidas
def verificar_credenciales():
    usuario = entrada_usuario.get()
    contrasena = entrada_contrasena.get()

    if not usuario or not contrasena:
        messagebox.showwarning("Campos vacíos", "Por favor ingresa usuario y contraseña.")
        return

    hash_sha256 = hashlib.sha256(contrasena.encode()).hexdigest()

    conexion = conectar()
    if conexion:
        try:
            cursor = conexion.cursor()
            consulta = "SELECT * FROM usuarios WHERE usuario = %s AND contrasena_hash = %s"
            cursor.execute(consulta, (usuario, hash_sha256))
            resultado = cursor.fetchone()
            cursor.close()
            conexion.close()

            if resultado:
                messagebox.showinfo("Bienvenido", "Inicio de sesión exitoso.")
            else:
                messagebox.showerror("Error", "Credenciales incorrectas.")
        except Error as e:
            messagebox.showerror("Error al verificar", str(e))

# Limpiar entradas
def limpiar_entradas():
    entrada_usuario.delete(0, tk.END)
    entrada_contrasena.delete(0, tk.END)

# Crear interfaz gráfica
ventana = tk.Tk()
ventana.title("Registro e Inicio de Sesión")
ventana.geometry("300x250")

tk.Label(ventana, text="Usuario:").pack(pady=5)
entrada_usuario = tk.Entry(ventana)
entrada_usuario.pack()

tk.Label(ventana, text="Contraseña:").pack(pady=5)
entrada_contrasena = tk.Entry(ventana, show="*")
entrada_contrasena.pack()

tk.Button(ventana, text="Registrar", command=insertar_usuario).pack(pady=10)
tk.Button(ventana, text="Iniciar Sesión", command=verificar_credenciales).pack(pady=5)

ventana.mainloop()
