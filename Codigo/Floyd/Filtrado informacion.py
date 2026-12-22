import re

#Guardamos los datos del fichero CSV en una tabla
def leer_tabla(nombre_fichero):
    Tabla=[]
    with open(nombre_fichero, "r", encoding="utf-8-sig") as archivo:
        for linea in archivo:
            #Usamos expresiones regulares para hacer una lista de cada dato que estan separados por coma y no tener en cuenta el salto de linea del final
            datos_linea=re.split(",", linea.strip())
            Tabla.append(datos_linea)
    return Tabla

#Filtramos la tabla elimnando 0 el formato sera (Quien llama, A quien llama, Cuantas veces)
def filtrar(tabla):
    Aristas=[]
    for i in range(1, len(tabla)):
        Quien_llama = int(tabla[i][0])
        for j in range(1, len(tabla[i])):
            Numero_llamadas = int(tabla[i][j])
            if Numero_llamadas > 0:
                A_quien_llama=int(tabla[0][j])
                Aristas.append((Quien_llama, A_quien_llama, Numero_llamadas))
    return Aristas

# Guardamos las aristas en un fichero
def guardar_aristas(aristas, nombre_fichero):
    nombre_salida = "Filtrado_" + nombre_fichero
    with open(nombre_salida, "w", encoding="utf-8") as salida:
        #En la primera línea se muestra el formato que sigue
        salida.write("Quien_llama,A_quien_llama,Cuantas_veces\n")
        for Quien_llama, A_quien_llama, Cuantas_veces in aristas:
            salida.write(f"{Quien_llama},{A_quien_llama},{Cuantas_veces}\n")

#Main para unir todos los pasos anteriores y que se ejecute
def main():
    nombre="DataSet_Llamadas.csv"
    tabla=leer_tabla(nombre)
    aristas=filtrar(tabla)
    guardar_aristas(aristas, nombre)
    print("Aristas guardadas; ", len(aristas))

if __name__ == '__main__':
    main()