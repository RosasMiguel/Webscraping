import duckdb
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from glob import glob
import random  # Para selección aleatoria de archivos

def analisis():
    sns.set(style="whitegrid", palette="muted")

    # Conexión a DuckDB en memoria
    con = duckdb.connect(database=':memory:')

    # Listar todos los archivos CSV en la carpeta
    archivos = glob('bases_profeco_limpias/*.csv')

    # Tomar 20 archivos aleatorios
    archivos_muestra = random.sample(archivos, 20)

    # Mostrar los archivos seleccionados
    print("Archivos seleccionados para análisis:")
    for archivo in archivos_muestra:
        print(f"- {archivo}")

    # Construir consulta para leer solo esos archivos
    archivos_str = ", ".join([f"'{a}'" for a in archivos_muestra])
    consulta_base = f"SELECT * FROM read_csv_auto([{archivos_str}], header=True)"

    df = con.execute(consulta_base).df()

    print("\nDatos cargados correctamente")
    print(f"Total de filas: {len(df):,}")
    print(f"Total de columnas: {len(df.columns)}\n")

    # Análisis univariado
    plt.figure(figsize=(8,5))
    sns.histplot(df["PRECIO"], bins=50, kde=True)
    plt.title("Distribución de precios (Análisis univariado)")
    plt.xlabel("Precio")
    plt.ylabel("Frecuencia")
    plt.tight_layout()
    plt.show()

    # Análisis bivariado
    plt.figure(figsize=(10,6))
    sns.boxplot(data=df, x="CATEGORIA", y="PRECIO")
    plt.title("Distribución de precios por categoría (Análisis bivariado)")
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()

    # Análisis multivariado
    num_df = df.select_dtypes(include=["number"])
    corr = num_df.corr(numeric_only=True)

    plt.figure(figsize=(8,6))
    sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f")
    plt.title("Matriz de correlación entre variables numéricas (Análisis multivariado)")
    plt.tight_layout()
    plt.show()



