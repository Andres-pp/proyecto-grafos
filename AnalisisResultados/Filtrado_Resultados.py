import re

ESTRATEGIAS = ["Resultados_BPP.txt", "Resultados_BPA.txt", "Resultados_BPP_ConMatrices.txt"]
CENTRALIDAD = ["Resultados_Floyd.txt", "Resultados_Dijkstra.txt"]


# Lee un fichero de resultados y devuelve una lista de filas con los valores (lo que va detrás de ": ")
def leer_fichero(nombre_fichero):
    filas = []
    with open(nombre_fichero, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if linea != "":
                partes = re.split("   ", linea)                    # las partes van separadas por 3 espacios
                valores = [p.split(": ")[1] for p in partes]        # nos quedamos con el valor de cada parte
                filas.append(valores)
    return filas


# Comprueba que todos los ficheros dan lo mismo y guarda el primero como CSV
def filtrar(ficheros, cabecera, salida):
    primero = leer_fichero(ficheros[0])
    for nombre in ficheros[1:]:
        if leer_fichero(nombre) == primero:
            print(nombre, "da el mismo resultado que", ficheros[0])
        else:
            print("CUIDADO:", nombre, "NO da el mismo resultado que", ficheros[0])

    with open(salida, "w", encoding="utf-8") as archivo:
        archivo.write(cabecera + "\n")
        for fila in primero:
            archivo.write(",".join(fila) + "\n")
    print("Filas guardadas en", salida, ";", len(primero))


def main():
    filtrar(ESTRATEGIAS, "Estrategia,Detenidos,Grupo_mas_grande,Detenido", "Filtrado_Estrategias.csv")
    filtrar(CENTRALIDAD, "Persona,Suma_distancias", "Filtrado_Centralidad.csv")


if __name__ == "__main__":
    main()