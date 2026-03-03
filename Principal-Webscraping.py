# Rosas González Miguel Ángel
# Sistemas Inteligentes: Exámen práctico P1

#Nota: El programa necesita que tenga instalado WinRar, por el uso de rarfile

import os 
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import rarfile
import shutil 
import Limpiar_Datos as ld
import analisisExploratorio as alE

url = "https://datos.profeco.gob.mx/datos_abiertos/qqp.php"

# Carpetas de trabajo
carpeta_descargas = "bases_profeco"
carpeta_extraccion = "bases_profeco_descomprimida"

# Creación de las carpetas donde se guardan los archivos .rar y una donde se descomprimen
os.makedirs(carpeta_descargas, exist_ok=True)
os.makedirs(carpeta_extraccion, exist_ok=True)

#Indica la ruta del ejecutable de WinRAR, si es que no esta configurado
rarfile.UNRAR_TOOL = r"C:\Program Files\WinRAR\unrar.exe"

session = requests.Session()
response = session.get(url)

if response.status_code != 200:
    print("Error al acceder a la página", response.status_code)
    exit()

soup = BeautifulSoup(response.text, "html.parser")
#Encontamos en la "sopa" todos los archivos que debemos descargar, contenidos en la etiqueta "a"
descargas = soup.find_all('a', href=lambda x: x and "file.php" in x)

print(f"Se encontraron {len(descargas)} enlaces de descarga.\n")

# Itera sobre los enlaces encontrados
for i, link in  enumerate(descargas):
    if i >= 11:  #Aquí puede cambiar el límite de las carpetas que lee de la página web
        break

    href = link.get("href")
    texto = link.text.strip().replace(" ", "_").replace("/", "-")
    url_archivo = urljoin(url, href)
    nombre_archivo = f"{texto or 'archivo_desconocido'}.rar"
    ruta_rar = os.path.join(carpeta_descargas, nombre_archivo)
    ruta_descomprimir = os.path.join(carpeta_extraccion, texto or "archivo")

    print(f"Descargando: {texto} con la dirección {url_archivo}")

    r = session.get(url_archivo, stream=True)
    if r.status_code == 200:
        with open(ruta_rar, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Guardado en: {ruta_rar}")

        #Descomprime el .rar en caso de que no haya un error
        try:
          with rarfile.RarFile(ruta_rar, "r") as rf:
            os.makedirs(ruta_descomprimir, exist_ok=True)
            rf.extractall(ruta_descomprimir)

        except rarfile.Error as e:
            print(f"Error al descomprimir {nombre_archivo}: {e}\n")

    else:
        print(f"Error al descargar ({r.status_code})\n")

print("Descarga completa.")

carpeta_raiz = "bases_profeco_descomprimida"

#Organizamos la carpeta para que no haya existencia de subcarpetas
print("\nReorganizando la carpeta bases_profeco_descomrpimida")
for root, dirs, files in os.walk(carpeta_raiz):
    for file in files:
        if file.lower().endswith(".csv"):
            origen = os.path.join(root, file)
            destino = os.path.join(carpeta_raiz, file)

            if not os.path.exists(destino):
                shutil.move(origen, destino)

print("Los .csv fueron movidos a la carpeta bases_profeco_descomprimida a nivel raíz: ", carpeta_raiz)

# Borramos la carpeta donde esta los archivos comprimidos para liberar espacio
for root, dirs, files in os.walk(carpeta_raiz, topdown=False):
    for d in dirs:
        ruta_carpeta = os.path.join(root, d)
        try:
            # Si la carpeta está vacía después de mover los archivos, elimínala
            if not os.listdir(ruta_carpeta):
                os.rmdir(ruta_carpeta)
                print(f"Carpeta vacía eliminada: {ruta_carpeta}")
        except Exception as e:
            print(f"No se pudo eliminar {ruta_carpeta}: {e}")

print("\nIniciando limpieza de datos de los archivos descargados...\n")

ld.limpiar_datos_p(
    carpeta_origen="bases_profeco_descomprimida",
    carpeta_limpia="bases_profeco_limpias",
)

alE.analisis()
