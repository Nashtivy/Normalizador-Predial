import pandas as pd
import os
import tkinter as tk
from tkinter import filedialog
import time
from datetime import datetime

# Configuración de Tkinter para seleccionar archivo y carpeta
def select_file():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(title="Selecciona el archivo de entrada", filetypes=[("Excel files", "*.xlsx")])
    return file_path

def select_folder():
    root = tk.Tk()
    root.withdraw()
    folder_path = filedialog.askdirectory(title="Selecciona la carpeta de destino")
    return folder_path

# Función para limpiar los bimestres  reemplazando 'AL' (o ' al ') por '-' y eliminando espacios adicionales
def limpiar_bimestres(bimestres):
    if isinstance(bimestres, str):
        return bimestres.upper().replace(' AL ', '-').replace('AL', '-').strip()
    return bimestres

def validar_bimestre(bimestres):
    """
    Valida y corrige el formato de los bimestres.

    Retorna un diccionario con:
    - valido
    - valor
    - corregido
    - mensaje
    """

    # Si viene vacío
    if pd.isna(bimestres) or str(bimestres).strip() == "":
        return {
            "valido": False,
            "valor": None,
            "corregido": False,
            "mensaje": "Celda vacía"
        }

    # Convertir a texto
    texto = str(bimestres).upper().strip()

    # Correcciones automáticas
    texto = texto.replace(" AL ", "-")
    texto = texto.replace("AL", "-")
    texto = texto.replace(" ", "")

    if texto == "PRIMERO":
        texto = "1"

    partes = texto.split("-")

    try:

        numeros = [int(x) for x in partes]

    except ValueError:

        return {
            "valido": False,
            "valor": texto,
            "corregido": False,
            "mensaje": "Contiene texto inválido"
        }

    # Validar rango permitido
    for n in numeros:

        if n < 1 or n > 6:

            return {
                "valido": False,
                "valor": texto,
                "corregido": False,
                "mensaje": "Bimestre fuera de rango"
            }

    return {
        "valido": True,
        "valor": texto,
        "corregido": texto != str(bimestres),
        "mensaje": "Correcto"
    }
def registrar_error(errores, fila, cuenta, año, valor, motivo):
    """
    Guarda un error encontrado durante la normalización.
    """

    errores.append({
        "Fila": fila,
        "Cuenta Predial": cuenta,
        "Año": año,
        "Valor encontrado": valor,
        "Motivo": motivo
    })
    
# Función para convertir lista de bimestres a rangos (formateados)
def convertir_a_rangos(bimestres):
    bimestres = sorted(set(bimestres))
    rangos = []
    inicio = bimestres[0]
    for i in range(1, len(bimestres)):
        if bimestres[i] != bimestres[i-1] + 1:
            rangos.append(f"{inicio}-{bimestres[i-1]}" if inicio != bimestres[i-1] else str(inicio))
            inicio = bimestres[i]
    rangos.append(f"{inicio}-{bimestres[-1]}" if inicio != bimestres[-1] else str(inicio))
    return ", ".join(rangos)

    ####
def cargar_hoja(file_path, col_primario, col_secundario):

    # Leer todas las hojas del archivo
    excel_file = pd.ExcelFile(file_path)
    sheet_name = excel_file.sheet_names[0]  # Seleccionar la primera hoja por defecto

    # Cargar temporalmente los datos para inspeccionar las columnas disponibles
    temp_df = pd.read_excel(file_path, sheet_name=sheet_name, nrows=0)  # Solo leer encabezados
    available_columns = temp_df.columns

    # Determinar qué columna usar
    if col_primario in available_columns:
        col_to_use = col_primario
    elif col_secundario in available_columns:
        col_to_use = col_secundario
    else:
        raise KeyError(f"Ninguna de las columnas '{col_primario}' o '{col_secundario}' está presente en el archivo.")

    # Leer los datos con la columna seleccionada
    df = pd.read_excel(file_path, sheet_name=sheet_name, dtype={'No.': str, col_to_use: str})
    return df, sheet_name, col_to_use

    ####
# Función principal para desagregar, normalizar y reorganizar la base de datos
def normalize_data(file_path, output_folder):
    # Iniciar contador de tiempo
    start_time = time.time()
    
    # Selección del archivo de entrada y carpeta de destino (ya no se ocupa por la interfaz)
    # file_path = select_file()
    # output_folder = select_folder()

# Llamar a la función cargar_datos_sin_hoja con el archivo seleccionado
    df, sheet_name, col_name = cargar_hoja(file_path, col_primario='CUENTA PREDIAL', col_secundario='Cuenta SACMEX')
    
    print("===================================")
    print("Archivo cargado correctamente")
    print("Hoja:", sheet_name)
    print("Columna encontrada:", col_name)
    print("Número de registros:", len(df))
    print(df.head())
    print("===================================")

# Crear una lista para almacenar los registros desagregados
    normalized_data = []
    errores = []

    # Recorrer cada fila del DataFrame
    for _, row in df.iterrows():
        base_data = row.to_dict()
        for year in range(2017, 2027):
            year_str = str(year)
            if year_str in row and pd.notna(row[year_str]):
               
                # Convertir el valor a string y limpiar espacios en blanco
                resultado = validar_bimestre(row[year_str])
                
                if not resultado["valido"]:
                        registrar_error(
                            errores,
                             _ + 2,
                            base_data.get(col_name, ""),
                            year,
                            row[year_str],
                            resultado["mensaje"]
                        )
                        continue
                # Si es válido, guardar el valor corregido  
                bimestres = resultado["valor"]
                
                # Verificar si el bimestre es un rango, individual, o si contiene texto específico como "primero"
                if bimestres.lower() == "primero":
                    normalized_data.append({**base_data, 'Año': year, 'Bimestre': 1})
                else:
                    bim_parts = bimestres.split('-')
                    if len(bim_parts) == 2:  # Rango de bimestres
                        try:
                            start_bim, end_bim = map(int, bim_parts)
                            for bimestre in range(start_bim, end_bim + 1):
                                normalized_data.append({**base_data, 'Año': year, 'Bimestre': bimestre})
                        except ValueError:
                            print(f"Error al procesar bimestres: {bimestres}")
                    elif len(bim_parts) == 1:  # Bimestre único
                        try:
                            bimestre = int(bim_parts[0])
                            normalized_data.append({**base_data, 'Año': year, 'Bimestre': bimestre})
                        except ValueError as e:
                            print("--------------------------------")
                            print("ERROR")
                            print("Valor recibido:", repr(bimestres))
                            print("Tipo:", type(bimestres))
                            print(e)
    # Crear un DataFrame normalizado
    normalized_df = pd.DataFrame(normalized_data)
    
    print("===================================")
    print("DataFrame normalizado")
    print("Filas:", len(normalized_df))
    print("Columnas:", normalized_df.columns.tolist())
    print(normalized_df.head())
    print("===================================")
    
    # Crear archivo con todos los registros
    current_date = datetime.now().strftime("'%Y-%m-%d_%H-%M-%S'")
    output_path = os.path.join(output_folder, f'Base_{col_name}_Normalizada_{current_date}.xlsx') 
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        normalized_df.to_excel(writer, index=False)

    # Crear archivo de valores únicos
    unique_df = normalized_df.drop_duplicates(subset=[col_name, 'Año', 'Bimestre']) 
    unique_output_path = os.path.join(output_folder, f'Base_{col_name}_Valores_Unicos_{current_date}.xlsx') 
    print("Guardando archivo en:")
    print(output_path)
    with pd.ExcelWriter(unique_output_path, engine='openpyxl') as writer:
        unique_df.to_excel(writer, index=False)
    
    # Reorganizar el DataFrame de valores únicos por rangos y año
    reorganized_data = (
        unique_df
        .groupby([col_name, 'Año'])['Bimestre']
        .apply(lambda x: convertir_a_rangos(sorted(x)))
        .reset_index()
    )
    reorganized_pivot = reorganized_data.pivot(index= col_name, columns='Año', values='Bimestre').fillna("")
    
    # Guardar el archivo reorganizado
    reorganized_output_path = os.path.join(output_folder, f'Base_{col_name}_VReorganizada_{current_date}.xlsx') 
    with pd.ExcelWriter(reorganized_output_path, engine='openpyxl') as writer:
        reorganized_pivot.to_excel(writer, index=True)
    if errores:

     errores_df = pd.DataFrame(errores)

     errores_output_path = os.path.join(
        output_folder,
        f'Errores_Normalizacion_{current_date}.xlsx'
    )

     with pd.ExcelWriter(
     errores_output_path,
     engine='openpyxl'
    ) as writer:

        errores_df.to_excel(writer, index=False)
        
    # Calcular tiempo de ejecución
    elapsed_time = time.time() - start_time
    print(f"Archivos generados exitosamente. Tiempo de ejecución: {elapsed_time:.2f} segundos")
    
    print("\n" + "=" * 45)
    print("         RESUMEN DEL PROCESO")
    print("=" * 45)
    
    print(f"📄 Registros originales: {len(df)}")
    print(f"📑 Registros normalizados: {len(normalized_df)}")
    
    if errores:
     print(f"⚠️ Errores encontrados: {len(errores)}")
     print(f"📄 Archivo de errores: {errores_output_path}")
    else:
     print("✅ No se detectaron errores.")
    
# Ejecutar la función de normalización
if __name__ == "__main__":
    normalize_data()
