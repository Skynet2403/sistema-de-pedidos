import mysql.connector as mysql
from mysql.connector.errors import Error
import os
import sys
from dotenv import load_dotenv
from tkinter import messagebox


def crear_conexion():
    try:
       # Detectar si se está ejecutando como script o como ejecutable
        if getattr(sys, 'frozen', False):
            # Si es ejecutable (.exe), usar la ruta del ejecutable
            application_path = os.path.dirname(sys.executable)
        else:
            # Si es script, usar la ruta base del proyecto (dos niveles arriba de este archivo)
            application_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

        # Construir y normalizar la ruta al .env
        env_path = os.path.abspath(os.path.join(application_path, 'env', '.env'))

        # Cargar el archivo .env
        load_dotenv(env_path)


        host = os.getenv("HOST")
        user = os.getenv("USER")
        password = os.getenv("PASSWORD")
        database = os.getenv("DATABASE")

        if host is None:
            messagebox.showerror("Error", f"No se encontró el host en el archivo .env en la ruta {env_path}")
            return
        elif user is None:
            messagebox.showerror("Error", f"No se encontró el usuario en el archivo .env en la ruta {env_path}")
            return
        elif password is None:        
            messagebox.showerror("Error", f"No se encontró la contraseña en el archivo .env en la ruta {env_path}")
            return
        elif database is None:
            messagebox.showerror("Error", f"No se encontró la base de datos en el archivo .env en la ruta {env_path}")
            return
        
        conexion = mysql.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        if conexion.is_connected():
            return conexion
    except Error as e:
        messagebox.showerror("Error", f"Error al conectar a MySQL: {e}")
        return None

crear_conexion()
