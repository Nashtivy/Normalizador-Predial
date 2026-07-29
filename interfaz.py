from tkinter import filedialog

import customtkinter as ctk
import os
import sys

from tkinter import filedialog
from normalizador import normalize_data

archivo_seleccionado = ""
carpeta_destino = ""

def seleccionar_excel():
    global archivo_seleccionado

    archivo = filedialog.askopenfilename(
        title="Selecciona un archivo Excel",
        filetypes=[("Archivos de Excel", "*.xlsx")]
    )

    if archivo:
       archivo_seleccionado = archivo

       archivo_label.configure(
         text=f"📄 Archivo: {os.path.basename(archivo)}"
)
        
def seleccionar_carpeta():
    global carpeta_destino

    carpeta = filedialog.askdirectory(
        title="Selecciona la carpeta de destino"
    )

    if carpeta:
        carpeta_destino = carpeta
        carpeta_label.configure(
    text=f"📁 Carpeta: {carpeta}"
    )
        
def iniciar_normalizacion():

    if not archivo_seleccionado:
        print("Selecciona un archivo primero.")
        return

    if not carpeta_destino:
        print("Selecciona una carpeta de destino.")
        return

    estado.configure(
        text="Estado: Procesando..."
    )

    ventana.update()

    normalize_data(
        archivo_seleccionado,
        carpeta_destino
    )

    estado.configure(
        text="Estado: ✅ Proceso terminado"
    )
def resource_path(relative_path):
    """Obtiene la ruta correcta tanto en desarrollo como en el .exe."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)
# -----------------------------
# Configuración inicial
# -----------------------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# -----------------------------
# Crear ventana
# -----------------------------
ventana = ctk.CTk()
ventana.title("Normalizador Predial")
ventana.geometry("800x550")
ventana.resizable(False, False)

# -----------------------------
# Colores
# -----------------------------
GUINDA = "#7A1F3D"
DORADO = "#C9A227"
BLANCO = "#FFFFFF"
NEGRO = "#000000"

# -----------------------------
# Frame principal
# -----------------------------
frame = ctk.CTkFrame(
    master=ventana,
    fg_color=GUINDA,
    corner_radius=0
)

frame.pack(fill="both", expand=True)

# -----------------------------
# Título
# -----------------------------
titulo = ctk.CTkLabel(
    master=frame,
    text="NORMALIZADOR PREDIAL",
    font=("Arial", 28, "bold"),
    text_color="white"
)

titulo.pack(pady=(30, 10))

# -----------------------------
# Subtítulo
# -----------------------------
subtitulo = ctk.CTkLabel(
    master=frame,
    text="Sistema de normalización de información",
    font=("Arial", 15),
    text_color="white"
)

subtitulo.pack(pady=(0, 35))

# -----------------------------
# Botón seleccionar archivo
# -----------------------------
btn_excel = ctk.CTkButton(
    master=frame,
    text="📄 Seleccionar archivo Excel",
    command=seleccionar_excel,
    width=300,
    height=45,
    fg_color=BLANCO,
    hover_color=DORADO,
    text_color=NEGRO,
    corner_radius=12
)

btn_excel.pack(pady=10)

# -----------------------------
# Botón carpeta destino
# -----------------------------
btn_carpeta = ctk.CTkButton(
    master=frame,
    text="📁 Seleccionar carpeta destino",
    command=seleccionar_carpeta,
    width=300,
    height=45,
    fg_color=BLANCO,
    hover_color=DORADO,
    text_color=NEGRO,
    corner_radius=12
)

btn_carpeta.pack(pady=10)


# -----------------------------
# Estado
# -----------------------------
archivo_label = ctk.CTkLabel(
    master=frame,
    text="📄 Archivo: Ninguno seleccionado",
    text_color="white",
    font=("Arial", 14)
)

archivo_label.pack(pady=(30,5))


carpeta_label = ctk.CTkLabel(
    master=frame,
    text="📁 Carpeta: Ninguna seleccionada",
    text_color="white",
    font=("Arial", 14)
)

carpeta_label.pack(pady=5)


estado = ctk.CTkLabel(
    master=frame,
    text="Estado: Esperando...",
    text_color="white",
    font=("Arial", 14, "bold")
)

estado.pack(pady=(5,25))

# -----------------------------
# Botón iniciar
# -----------------------------
btn_iniciar = ctk.CTkButton(
    master=frame,
    text="▶ INICIAR",
    command=iniciar_normalizacion,
    width=220,
    height=50,
    fg_color=BLANCO,
    hover_color=DORADO,
    text_color=NEGRO,
    corner_radius=15,
    font=("Arial", 15, "bold")
)

btn_iniciar.pack(pady=45)

# -----------------------------
# Ejecutar ventana
# -----------------------------
ventana.mainloop()