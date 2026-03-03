import os
import pandas as pd
import numpy as np

def limpiar_datos_p(carpeta_origen="bases_profeco2", carpeta_limpia="bases_profeco_limpias"):
    #Creación de la carpeta donde almacenamos la información limipia
    os.makedirs(carpeta_limpia, exist_ok=True)
    dataframes = []

    #Le colocamos nombre a las columnas para facilitar su lectura
    FINAL_COL_NAMES = [
        'NOMBRE PRODUCTO', 'PRESENTACION', 'MARCA', 'CATEGORIA', 'SUBCATEGORIA',
        'PRECIO', 'FECHA', 'NOMBRE COMERCIAL', 'TIPO ESTABLECIMIENTO',
        'ESTABLECIMIENTO', 'DIRECCION COMPLETA', 'ESTADO', 'MUNICIPIO',
        'LATITUD', 'LONGITUD'
    ]

    def limpiar_texto(valor):
        # Limpia cadenas de texto y corrige codificación.
        if isinstance(valor, str):
            valor = valor.strip()
            valor = (
                valor.replace("", "Ñ")
                .replace("Ã“", "Ó")
                .replace("Ã‰", "É")
                .replace("Ã±", "ñ")
                .replace("  ", " ")
            )
            return valor.lower().strip()
        return valor

    # Limpia de archivos 
    def limpiar_csv(ruta_csv):
        try:
            print(f"\nProcesando: {ruta_csv}")
            
            # Detectar delimitador automáticamente
            with open(ruta_csv, 'r', encoding='latin-1') as f:
                sample = f.read(2048)
                delimiter = ';' if sample.count(';') > sample.count(',') else ','

            # Asignamos los nombres a las columnas
            df = pd.read_csv(
                ruta_csv,
                header=None,
                names=FINAL_COL_NAMES,
                encoding='latin-1',
                delimiter=delimiter,
                on_bad_lines='skip'
            )

            print(f"Columnas detectadas: {len(df.columns)}")

            # Manejo de duplicados
            num_duplicates = df.duplicated().sum()
            if num_duplicates > 0:
                df = df.drop_duplicates()
                print(f"{num_duplicates} filas duplicadas eliminadas.")

            # Limpieza de texto y valores nulos
            text_cols = [
                'NOMBRE PRODUCTO', 'PRESENTACION', 'MARCA', 'CATEGORIA', 'SUBCATEGORIA',
                'NOMBRE COMERCIAL', 'TIPO ESTABLECIMIENTO', 'ESTABLECIMIENTO',
                'DIRECCION COMPLETA', 'ESTADO', 'MUNICIPIO'
            ]

            for col in text_cols:
                if col in df.columns:
                    df[col] = df[col].astype(str).replace('nan', np.nan)
                    df[col] = df[col].fillna('desconocida')
                    df[col] = df[col].apply(limpiar_texto)

            # Conversión de tipos
            # --- Coordenadas ---
            for col in ['LATITUD', 'LONGITUD']:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                    df[col] = df[col].fillna(0.0)

            # --- Precio ---
            if 'PRECIO' in df.columns:
                df['PRECIO'] = pd.to_numeric(df['PRECIO'], errors='coerce')
                median_price = df['PRECIO'].median(skipna=True)
                df['PRECIO'] = df['PRECIO'].fillna(median_price)

            #Archicos .cvs limpios
            nombre_salida = os.path.basename(ruta_csv).replace(".csv", "_limpio.csv")
            ruta_salida = os.path.join(carpeta_limpia, nombre_salida)
            df.to_csv(ruta_salida, index=False, encoding="utf-8-sig")

            print(f"Archivo limpio guardado en: {ruta_salida}")
            dataframes.append(df)

        except Exception as e:
            print(f"Error procesando {ruta_csv}: {e}")

    # Procesar los CSV de la carpeta
    for carpeta, _, archivos in os.walk(carpeta_origen):
        for archivo in archivos:
            if archivo.lower().endswith(".csv"):
                limpiar_csv(os.path.join(carpeta, archivo))

    print("\nLimpieza de datos completada.")

