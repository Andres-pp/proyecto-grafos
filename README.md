# Operación Caviar: análisis de una red criminal con grafos

Proyecto de Algoritmos y Estructuras de Datos I (tema 4, grafos). Ingeniería Informática, Universidad de Murcia, curso 2026/2027.

Analizamos la red de narcotráfico de la Operación Caviar (Montreal, 1994-1996), reconstruida a partir de escuchas policiales. Cada persona es un nodo y cada arista une a dos personas que hablaron por teléfono. Queremos responder a dos preguntas:

- ¿Qué estrategia de detenciones rompe antes la red?
- ¿Quién es la persona más céntrica?

La memoria completa está en [Memoria.pdf](Memoria.pdf).

## Resultados principales

- La red tiene 110 personas, 205 conexiones y **12 puntos de articulación**.
- La persona más céntrica es la **1**.
- Número de detenciones necesarias para romper la banda:

| Estrategia | Romper el 50 % | Romper el 75 % | Romper el 90 % |
|---|---|---|---|
| Por grado | 5 | 8 | 10 |
| Por puntos de articulación | 5 | 8 | 10 |
| Al azar | 49 | 79 | 96 |

![Comparación de las tres estrategias](AnalisisResultados/Imagenes/06_grafica_todas_estrategias.png)

## Contenido del repositorio

| Carpeta | Contenido | Qué genera |
|---|---|---|
| `Codigo/BPP` | Puntos de articulación con búsqueda en profundidad (listas) | `Resultados_BPP.txt` |
| `Codigo/BPA` | Puntos de articulación con el método ingenuo | `Resultados_BPA.txt` |
| `Codigo/BPP_ConMatrices` | Igual que BPP, con matriz de adyacencia | `Resultados_BPP_ConMatrices.txt` |
| `Codigo/Dijkstra` | Persona más céntrica con Dijkstra | `Resultados_Dijkstra.txt` |
| `Codigo/Floyd` | Persona más céntrica con Floyd | `Resultados_Floyd.txt` |
| `Codigo/Dibujo_ciudad` | Dibujo de la red como una ciudad en 3D | Ventana interactiva |
| `AnalisisResultados` | Comprobación de resultados, tablas y gráficas | 17 imágenes en `Imagenes` |
| `Tiempos` | Capturas de las mediciones de tiempo | |

## Requisitos

- Linux, con `g++` y `make` para los programas en C++.
- Python 3 con la librería `matplotlib` para las tablas y gráficas.
- Para el dibujo en 3D, opcional: Python 3.12 o superior y las librerías de `Codigo/Dibujo_ciudad/requirements.txt` (ursina, networkx, scipy y pillow).

## Guía de ejecución

Los pasos se siguen en orden. Todos los comandos parten de la carpeta principal del proyecto, donde están `Codigo` y `AnalisisResultados`.

### 1. Descargar el proyecto

Se descarga con el botón **Code > Download ZIP** y se descomprime, o con:

```bash
git clone https://github.com/Andres-pp/proyecto-grafos.git
cd proyecto-grafos
```

### 2. Ejecutar cada algoritmo

Primero se filtra la información del DataSet, después se compila y se ejecuta el programa y, por último, se copian los resultados a `AnalisisResultados`:

```bash
cd Codigo/nombre_algoritmo
python3 "Filtrado informacion.py"
make
./a.out
cp Resultados_nombre_algoritmo.txt Filtrado_DataSet_Llamadas.csv ../../AnalisisResultados/
cd ../..
```

Este paso se repite 5 veces, una por cada algoritmo. Solo hay que cambiar `nombre_algoritmo` por `BPP`, `BPA`, `BPP_ConMatrices`, `Dijkstra` o `Floyd`. Por ejemplo, para BPP:

```bash
cd Codigo/BPP
python3 "Filtrado informacion.py"
make
./a.out
cp Resultados_BPP.txt Filtrado_DataSet_Llamadas.csv ../../AnalisisResultados/
cd ../..
```

`Filtrado informacion.py` convierte la matriz original `DataSet_Llamadas.csv` en la lista de aristas `Filtrado_DataSet_Llamadas.csv`, con 295 filas.

### 3. Dibujo de la red en 3D (opcional)

Se abre una ventana interactiva con diferentes opciones. Necesita Python 3.12 o superior y haber hecho antes el paso 2.

```bash
cd Codigo/Dibujo_ciudad
pip install -r requirements.txt
python3 Ciudad_red.py
cd ../..
```

Si al instalar aparece el error "externally-managed-environment", se usa este comando en su lugar:

```bash
pip install --break-system-packages -r requirements.txt
```

### 4. Filtrado de los resultados, tablas y gráficas

Hace falta `matplotlib`, que se instala una sola vez con el primer comando (pedirá la contraseña del usuario).

```bash
sudo apt install python3-matplotlib
cd AnalisisResultados
python3 Filtrado_Resultados.py
python3 TablasyGraficos.py
cd ..
```

- `Filtrado_Resultados.py` comprueba que BPA y la versión con matriz dan lo mismo que BPP, y que Dijkstra da lo mismo que Floyd. También genera `Filtrado_Estrategias.csv` y `Filtrado_Centralidad.csv`.
- `TablasyGraficos.py` guarda las 17 tablas y gráficas en la carpeta `Imagenes`.

## Comparación de tiempos

Medidos con el comando `time` de Linux: media del valor `real` en 5 ejecuciones. Los programas se compilan sin opciones de optimización.

| Programa | Tiempo medio |
|---|---|
| BPP (listas) | 11,2 ms |
| BPA (ingenuo) | 109,6 ms |
| BPP con matrices | 45,4 ms |
| Dijkstra desde cada persona | 29,0 ms |
| Floyd | 14,0 ms |

BPP es unas 10 veces más rápido que BPA y unas 4 veces más rápido que la versión con matriz. Floyd es unas 2 veces más rápido que Dijkstra desde cada persona.

## Resultados siempre iguales

Las estrategias por grado y por puntos de articulación, Floyd y Dijkstra no dependen del azar, así que siempre dan el mismo resultado. La estrategia al azar usa `rand()` sin llamar a `srand()`, de modo que la secuencia de números es siempre la misma. Solo podría cambiar en otro sistema, como Windows o Mac, y por eso recomendamos ejecutarlo en Linux.

## Datos

Los datos no son nuestros. Proceden del conjunto *Caviar* de [UCINET](https://sites.google.com/site/ucinetsoftware/datasets/covert-networks/caviar), reconstruido a partir de:

> Morselli, C. (2009). *Inside Criminal Networks*. Nueva York: Springer.

## Uso de la IA

El uso que hemos hecho de la inteligencia artificial está documentado en un apartado de la [memoria](Memoria.pdf).

## Autores

- **Andrés Ponce Perea**
- **Victoria Gimeno Avilés**
