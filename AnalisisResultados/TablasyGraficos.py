import os
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.transforms import offset_copy

# ================== COLORES (estilo policía: azul marino + dorado de placa) ==================
MARINO = "#1F4E79"         # grado
AZUL_CLARO = "#6E9CC9"     # articulación
GRIS = "#B5B9BF"           # azar
DORADO = "#B8912A"         # solo para destacar
TEXTO = "#1A1A1A"
TEXTO_SUAVE = "#5A5F66"
FONDO_FILA = "#F2F4F7"
COLORES = {"grado": MARINO, "articulacion": AZUL_CLARO, "azar": GRIS}
NOMBRES = {"grado": "Por grado", "articulacion": "Por articulación", "azar": "Al azar"}

# Puntos de articulación que saca el programa BPP por pantalla (no van en ningún fichero de resultados)
PUNTOS_ARTICULACION = ["1", "3", "82", "89", "12", "76", "87", "81", "37", "41", "103", "107"]

CARPETA = os.path.dirname(os.path.abspath(__file__))
SALIDA = "Imagenes"        # todas las imágenes se guardan en esta subcarpeta

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": GRIS,
    "axes.labelcolor": TEXTO_SUAVE,
    "xtick.color": TEXTO_SUAVE,
    "ytick.color": TEXTO_SUAVE,
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
    "axes.titlecolor": MARINO,
})


# ================== LECTURA DE DATOS ==================

# Filtrado_Estrategias.csv -> para cada estrategia: listas de detenidos, grupo más grande y quién
def leer_estrategias(nombre_fichero):
    datos = {}
    with open(nombre_fichero, "r", encoding="utf-8") as archivo:
        archivo.readline()
        for linea in archivo:
            estrategia, detenidos, mayor, detenido = linea.strip().split(",")
            if estrategia not in datos:
                datos[estrategia] = {"detenidos": [], "mayor": [], "quien": []}
            datos[estrategia]["detenidos"].append(int(detenidos))
            datos[estrategia]["mayor"].append(int(mayor))
            datos[estrategia]["quien"].append(detenido)
    return datos


# Filtrado_Centralidad.csv -> lista (persona, suma) ordenada de más a menos céntrica
def leer_centralidad(nombre_fichero):
    personas = []
    with open(nombre_fichero, "r", encoding="utf-8") as archivo:
        archivo.readline()
        for linea in archivo:
            persona, suma = linea.strip().split(",")
            personas.append((persona, float(suma)))
    return sorted(personas, key=lambda p: p[1])


# Filtrado_DataSet_Llamadas.csv -> datos generales de la red y contactos de cada persona
def leer_red(nombre_fichero):
    contactos = {}         # persona -> conjunto de personas con las que habla
    llamadas = {}          # persona -> llamadas totales en las que participa
    parejas = set()
    total_llamadas = 0
    with open(nombre_fichero, "r", encoding="utf-8") as archivo:
        archivo.readline()
        for linea in archivo:
            a, b, veces = linea.strip().split(",")
            veces = int(veces)
            total_llamadas += veces
            parejas.add((min(a, b, key=int), max(a, b, key=int)))   # a-b y b-a son la misma conexión
            for x, y in [(a, b), (b, a)]:
                contactos.setdefault(x, set()).add(y)
                llamadas[x] = llamadas.get(x, 0) + veces
    return {"contactos": contactos, "llamadas": llamadas, "conexiones": len(parejas), "total_llamadas": total_llamadas}


# Devuelve True si dos ficheros de resultados tienen exactamente las mismas líneas
def mismo_contenido(fichero1, fichero2):
    with open(fichero1, encoding="utf-8") as f1, open(fichero2, encoding="utf-8") as f2:
        return f1.read().strip() == f2.read().strip()


# Cuántas detenciones hacen falta para que el grupo más grande baje a 'limite' o menos
def detenciones_hasta(mayor, limite):
    i = 0
    while mayor[i] > limite:
        i += 1
    return i


# ================== AYUDAS DE DIBUJO ==================

# Pone el título arriba del todo, una línea dorada debajo (como una placa) y el subtítulo.
# Todo se coloca POR ENCIMA de la figura (medido en puntos), así nunca pisa la gráfica ni la tabla
def poner_titulo(fig, titulo, subtitulo=""):
    arriba = fig.transFigure
    fig.text(0.0, 1.0, titulo, ha="left", va="bottom", fontsize=16, weight="bold", color=MARINO,
             transform=offset_copy(arriba, fig=fig, y=34, units="points"))
    fig.add_artist(Line2D([0.0, 1.0], [1.0, 1.0], color=DORADO, linewidth=2.5,
                          transform=offset_copy(arriba, fig=fig, y=28, units="points")))
    fig.text(0.0, 1.0, subtitulo, ha="left", va="bottom", fontsize=10.5, color=TEXTO_SUAVE,
             transform=offset_copy(arriba, fig=fig, y=10, units="points"))


def guardar(fig, nombre):
    fig.savefig(os.path.join(SALIDA, nombre), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# Tabla como imagen: cabecera azul marino, filas alternas y las celdas de 'resaltar' en dorado y negrita
def dibujar_tabla(titulo, subtitulo, cabecera, filas, nombre_png, resaltar=[]):
    anchos = []
    for c in range(len(cabecera)):
        largo = max([len(str(cabecera[c]))] + [len(str(f[c])) for f in filas])
        anchos.append(largo * 0.11 + 0.5)
    fig = plt.figure(figsize=(max(sum(anchos), 7), 0.42 * (len(filas) + 1)))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    tabla = ax.table(cellText=filas, colLabels=cabecera, cellLoc="center", bbox=[0, 0, 1, 1],
                     colWidths=[a / sum(anchos) for a in anchos])
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(11)
    for (fila, columna), celda in tabla.get_celld().items():
        celda.set_edgecolor("white")
        celda.set_linewidth(2)
        if fila == 0:
            celda.set_facecolor(MARINO)
            celda.set_text_props(color="white", weight="bold")
        else:
            celda.set_facecolor(FONDO_FILA if fila % 2 == 1 else "white")
            celda.set_text_props(color=TEXTO)
            if (fila - 1, columna) in resaltar:
                celda.set_text_props(color=DORADO, weight="bold")
    poner_titulo(fig, titulo, subtitulo)
    guardar(fig, nombre_png)


# ================== 1. DATOS DE LA RED ==================

def tabla_datos_red(red, total):
    grados = [len(red["contactos"][p]) for p in red["contactos"]]
    filas = [
        ["Personas (nodos)", total],
        ["Conexiones (aristas)", red["conexiones"]],
        ["Llamadas interceptadas", red["total_llamadas"]],
        ["Media de contactos por persona", f"{sum(grados) / len(grados):.2f}"],
        ["Máximo de contactos de una persona", max(grados)],
        ["Personas con un solo contacto", grados.count(1)],
        ["Puntos de articulación", len(PUNTOS_ARTICULACION)],
    ]
    dibujar_tabla("Datos de la red de Operación Caviar", "Grafo no dirigido y ponderado por número de llamadas",
                  ["Dato", "Valor"], filas, "01_tabla_datos_red.png", [(6, 1)])


def grafica_contactos(red):
    ranking = sorted(red["contactos"], key=lambda p: len(red["contactos"][p]), reverse=True)[:10]
    nombres = ["Persona " + p for p in ranking][::-1]
    valores = [len(red["contactos"][p]) for p in ranking][::-1]
    colores = [DORADO if p in PUNTOS_ARTICULACION else MARINO for p in ranking][::-1]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    barras = ax.barh(nombres, valores, color=colores, height=0.65)
    ax.bar_label(barras, padding=4, color=TEXTO_SUAVE)
    ax.set_xlabel("Número de personas distintas con las que habla (grado)")
    ax.grid(axis="x", color="#eeeeee")
    ax.set_axisbelow(True)
    ax.legend(handles=[Patch(color=DORADO, label="Es punto de articulación"), Patch(color=MARINO, label="No lo es")],
              frameon=False, loc="lower right")
    poner_titulo(fig, "Las 10 personas con más contactos", "Grado de cada nodo en el grafo")
    guardar(fig, "02_grafica_contactos.png")


# ================== 2. ESTRATEGIAS: CADA UNA Y TODAS JUNTAS ==================

def tabla_resumen_estrategias(datos, total):
    azar_50 = detenciones_hasta(datos["azar"]["mayor"], total * 0.5)
    filas = []
    for e in datos:
        m = datos[e]["mayor"]
        mitad = detenciones_hasta(m, total * 0.5)
        filas.append([NOMBRES[e], mitad, detenciones_hasta(m, total * 0.25), detenciones_hasta(m, total * 0.10),
                      m[1], m[5], m[10], "—" if e == "azar" else f"{azar_50 / mitad:.1f} veces más"])
    resaltar = []
    for c in range(1, 7):
        mejor = min(f[c] for f in filas)
        for f in range(len(filas)):
            if filas[f][c] == mejor:
                resaltar.append((f, c))
    cabecera = ["Estrategia", "Romper 50 %", "Romper 75 %", "Romper 90 %",
                "Grupo tras 1", "Grupo tras 5", "Grupo tras 10", "Eficacia vs azar"]
    dibujar_tabla("Resumen de las tres estrategias",
                  "Detenciones necesarias para romper la banda y tamaño del grupo más grande que queda",
                  cabecera, filas, "03_tabla_resumen_estrategias.png", resaltar)


def tabla_grupo(datos):
    momentos = [0, 1, 2, 3, 5, 10, 15, 20]
    cabecera = ["Detenidos"] + [str(m) for m in momentos]
    filas = [[NOMBRES[e]] + [datos[e]["mayor"][m] for m in momentos] for e in datos]
    resaltar = []
    for c in range(2, len(cabecera)):
        mejor = min(f[c] for f in filas)
        for f in range(len(filas)):
            if filas[f][c] == mejor:
                resaltar.append((f, c))
    dibujar_tabla("Tamaño del grupo conectado más grande", "Personas que siguen conectadas según el número de detenidos",
                  cabecera, filas, "04_tabla_grupo.png", resaltar)


# Una gráfica por estrategia: su línea destacada y las otras dos de fondo en gris claro
def grafica_cada_estrategia(datos, total):
    fig, ejes = plt.subplots(1, 3, figsize=(15, 4.8), sharey=True)
    for ax, e in zip(ejes, datos):
        for otra in datos:
            if otra != e:
                ax.step(datos[otra]["detenidos"], datos[otra]["mayor"], where="post", color="#E4E6EA", linewidth=1.5)
        ax.step(datos[e]["detenidos"], datos[e]["mayor"], where="post", color=COLORES[e] if e != "azar" else "#8A9099",
                linewidth=2.8)
        mitad = detenciones_hasta(datos[e]["mayor"], total * 0.5)
        ax.axhline(total / 2, color=DORADO, linestyle=":", linewidth=1.3)
        ax.scatter([mitad], [datos[e]["mayor"][mitad]], s=80, color=DORADO, edgecolor="white", linewidth=2, zorder=5)
        ax.annotate(f"Mitad rota con\n{mitad} detenciones", (mitad, datos[e]["mayor"][mitad]),
                    xytext=(mitad + 12, 80), color=DORADO, weight="bold", fontsize=10,
                    arrowprops=dict(arrowstyle="->", color=DORADO))
        ax.set_title(NOMBRES[e], loc="left")
        ax.set_xlabel("Número de detenidos")
        ax.set_xlim(0, 110)
        ax.set_ylim(0, 115)
        ax.grid(axis="y", color="#eeeeee")
    ejes[0].set_ylabel("Personas en el grupo más grande")
    plt.tight_layout()
    poner_titulo(fig, "Evolución de cada estrategia por separado",
                 "En color la estrategia de cada gráfica; en gris claro las otras dos para comparar · línea punteada: mitad de la banda")
    guardar(fig, "05_grafica_cada_estrategia.png")


# Las tres juntas, solo las primeras 25 detenciones (donde está la diferencia), con el nombre al final de cada línea
def grafica_todas_estrategias(datos, total):
    fig, ax = plt.subplots(figsize=(11, 5.5))
    limite = 25
    for e in ["azar", "articulacion", "grado"]:
        x = datos[e]["detenidos"][:limite + 1]
        y = datos[e]["mayor"][:limite + 1]
        estilo = "--" if e == "articulacion" else "-"
        ancho = 2.2 if e == "articulacion" else 3.2
        ax.step(x, y, estilo, where="post", color=COLORES[e], linewidth=ancho, label=NOMBRES[e])
        ax.plot(x, y, "o", color=COLORES[e], markersize=4)
    ax.axhline(total / 2, color=DORADO, linestyle=":", linewidth=1.3)
    ax.text(limite, total / 2 + 2, "mitad de la banda", color=DORADO, ha="right", fontsize=10)
    ax.text(limite + 0.4, datos["azar"]["mayor"][limite], "Al azar", color="#8A9099", va="center", weight="bold")
    ax.text(limite + 0.4, datos["grado"]["mayor"][limite] + 4, "Por grado y\npor articulación\n(casi iguales)",
            color=MARINO, va="bottom", weight="bold", fontsize=10)
    ax.set_xlim(0, limite + 5)
    ax.set_ylim(0, 115)
    ax.set_xticks(range(0, limite + 1, 5))
    ax.set_xlabel("Número de detenidos")
    ax.set_ylabel("Personas en el grupo más grande")
    ax.grid(axis="y", color="#eeeeee")
    ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(0.85, 1))
    poner_titulo(fig, "Comparación de las tres estrategias", "Primeras 25 detenciones, que es donde se ve la diferencia")
    guardar(fig, "06_grafica_todas_estrategias.png")


def grafica_detenciones_necesarias(datos, total):
    objetivos = [("Romper el 50 %", 0.50), ("Romper el 75 %", 0.25), ("Romper el 90 %", 0.10)]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ancho = 0.26
    for k, e in enumerate(datos):
        valores = [detenciones_hasta(datos[e]["mayor"], total * p) for _, p in objetivos]
        posiciones = [i + (k - 1) * ancho for i in range(len(objetivos))]
        barras = ax.bar(posiciones, valores, ancho - 0.03, color=COLORES[e], label=NOMBRES[e])
        ax.bar_label(barras, padding=3, color=TEXTO, weight="bold")
    ax.set_xticks(range(len(objetivos)))
    ax.set_xticklabels([o[0] for o in objetivos])
    ax.set_ylabel("Detenciones necesarias")
    ax.set_ylim(0, 110)
    ax.grid(axis="y", color="#eeeeee")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left")
    poner_titulo(fig, "¿Cuántas detenciones hacen falta?", "Menos barra = estrategia más eficaz")
    guardar(fig, "07_grafica_detenciones_necesarias.png")


# Cuántas personas se desconectan con cada una de las 10 primeras detenciones
def grafica_impacto_detencion(datos):
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ancho = 0.26
    for k, e in enumerate(datos):
        m = datos[e]["mayor"]
        caidas = [m[i - 1] - m[i] for i in range(1, 11)]
        posiciones = [i + (k - 1) * ancho for i in range(1, 11)]
        ax.bar(posiciones, caidas, ancho - 0.03, color=COLORES[e], label=NOMBRES[e])
    ax.set_xticks(range(1, 11))
    ax.set_xlabel("Número de la detención")
    ax.set_ylabel("Personas que se separan del grupo")
    ax.grid(axis="y", color="#eeeeee")
    ax.set_axisbelow(True)
    ax.legend(frameon=False)
    poner_titulo(fig, "Impacto de cada detención", "Cuánto encoge el grupo más grande con cada una de las 10 primeras detenciones")
    guardar(fig, "08_grafica_impacto_detencion.png")


def tabla_primeros_detenidos(datos):
    filas = []
    resaltar = []
    for i in range(1, 16):
        g = datos["grado"]["quien"][i]
        a = datos["articulacion"]["quien"][i]
        filas.append([i, g, a, datos["azar"]["quien"][i]])
        if g != a:
            resaltar.append((i - 1, 1))
            resaltar.append((i - 1, 2))
    dibujar_tabla("Orden de detención de cada estrategia",
                  "Las 15 primeras personas detenidas · en dorado, donde grado y articulación dejan de coincidir",
                  ["Orden", "Por grado", "Por articulación", "Al azar"], filas, "09_tabla_primeros_detenidos.png", resaltar)


# ================== 3. CENTRALIDAD (FLOYD Y DIJKSTRA) ==================

def tabla_centralidad(personas, primeros):
    filas = []
    resaltar = []
    for i in range(10):
        p, suma = personas[i]
        filas.append([i + 1, p, f"{suma:.4f}", "Sí" if p in primeros else "No",
                      "Sí" if p in PUNTOS_ARTICULACION else "No"])
        if p in primeros and p in PUNTOS_ARTICULACION:
            resaltar.append((i, 1))
    dibujar_tabla("Las 10 personas más céntricas", "Menor suma de distancias al resto (Floyd y Dijkstra) · en dorado, las que cumplen todo",
                  ["Puesto", "Persona", "Suma de distancias", "¿Entre 10 primeros detenidos?", "¿Punto de articulación?"],
                  filas, "10_tabla_centralidad.png", resaltar)


def tabla_menos_centricas(personas):
    ultimas = personas[-10:][::-1]
    filas = [[len(personas) - i, p, f"{s:.4f}"] for i, (p, s) in enumerate(ultimas)]
    dibujar_tabla("Las 10 personas más aisladas", "Mayor suma de distancias: están en la periferia de la red",
                  ["Puesto", "Persona", "Suma de distancias"], filas, "11_tabla_menos_centricas.png")


def grafica_centralidad(personas, primeros):
    top = personas[:10]
    nombres = ["Persona " + p[0] for p in top][::-1]
    sumas = [p[1] for p in top][::-1]
    colores = [DORADO if p[0] in primeros else MARINO for p in top][::-1]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    barras = ax.barh(nombres, sumas, color=colores, height=0.65)
    ax.bar_label(barras, labels=[f"{s:.3f}" for s in sumas], padding=4, fontsize=9, color=TEXTO_SUAVE)
    ax.set_xlim(34.8, 36.5)
    ax.set_xlabel("Suma de distancias (menos = más céntrica) · el eje no empieza en 0")
    ax.grid(axis="x", color="#eeeeee")
    ax.set_axisbelow(True)
    ax.legend(handles=[Patch(color=DORADO, label="También entre los 10 primeros detenidos"), Patch(color=MARINO, label="Solo céntrica")],
              frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=10)
    poner_titulo(fig, "Las 10 personas más céntricas", "Resultado de Floyd y Dijkstra (dan exactamente lo mismo)")
    guardar(fig, "12_grafica_centralidad.png")


# Cómo se reparten las 110 personas según su suma de distancias
def grafica_distribucion_centralidad(personas):
    sumas = [s for _, s in personas]
    fig, ax = plt.subplots(figsize=(10, 5))
    n, bordes, barras = ax.hist(sumas, bins=range(30, 260, 10), color=AZUL_CLARO, edgecolor="white", linewidth=2)
    barras[0].set_facecolor(DORADO)
    ax.annotate(f"{int(n[0])} personas muy céntricas,\nentre ellas los cabecillas (1, 3, 87, 85, 76)", (35, n[0]), xytext=(70, n[0] - 2),
                color=DORADO, weight="bold", arrowprops=dict(arrowstyle="->", color=DORADO))
    ax.set_xlabel("Suma de distancias al resto de la banda")
    ax.set_ylabel("Número de personas")
    ax.grid(axis="y", color="#eeeeee")
    ax.set_axisbelow(True)
    poner_titulo(fig, "Reparto de la centralidad en toda la banda", "Pocas personas muy céntricas y muchas en la periferia")
    guardar(fig, "13_grafica_distribucion_centralidad.png")


# ================== 4. CRUCE DE LAS TRES MEDIDAS ==================

def tabla_cruce(datos, personas):
    primeros = datos["grado"]["quien"][1:11]
    centricas = [p for p, _ in personas[:10]]
    candidatos = []
    for p in primeros + centricas + PUNTOS_ARTICULACION:
        if p not in candidatos:
            candidatos.append(p)
    filas = []
    for p in candidatos:
        medidas = (p in primeros) + (p in centricas) + (p in PUNTOS_ARTICULACION)
        if medidas >= 2:
            filas.append([p, "Sí" if p in centricas else "No", "Sí" if p in primeros else "No",
                          "Sí" if p in PUNTOS_ARTICULACION else "No", f"{medidas} de 3"])
    filas.sort(key=lambda f: f[4], reverse=True)
    resaltar = [(i, 0) for i in range(len(filas)) if filas[i][4] == "3 de 3"]
    resaltar += [(i, 4) for i in range(len(filas)) if filas[i][4] == "3 de 3"]
    dibujar_tabla("Personas clave según las tres medidas", "Aparecen en al menos 2 de las 3 listas · en dorado, en las 3",
                  ["Persona", "10 más céntricas", "10 primeros detenidos", "Punto de articulación", "Coincidencias"],
                  filas, "14_tabla_cruce.png", resaltar)


# ================== 5. COMPROBACIÓN Y EFICIENCIA ==================

def tabla_comprobacion():
    pares = [("BPA (ingenuo)", "Resultados_BPA.txt", "BPP", "Resultados_BPP.txt"),
             ("BPP con matrices", "Resultados_BPP_ConMatrices.txt", "BPP", "Resultados_BPP.txt"),
             ("Dijkstra", "Resultados_Dijkstra.txt", "Floyd", "Resultados_Floyd.txt")]
    filas = []
    resaltar = []
    for i, (n1, f1, n2, f2) in enumerate(pares):
        igual = mismo_contenido(f1, f2)
        filas.append([n1, n2, "Sí, idéntico" if igual else "NO"])
        resaltar.append((i, 2))
    dibujar_tabla("Comprobación de las implementaciones", "Las distintas versiones dan exactamente el mismo resultado",
                  ["Programa", "Comparado con", "¿Mismo resultado?"], filas, "15_tabla_comprobacion.png", resaltar)


def tabla_eficiencia(n, a):
    filas = [
        ["BPP (listas)", "Puntos de articulación", "O(n + a)", f"{n + a:,}".replace(",", "."), f"{2 * a:,}".replace(",", ".")],
        ["BPA ingenuo (listas)", "Puntos de articulación", "O(n·(n + a))", f"{n * (n + a):,}".replace(",", "."), f"{2 * a:,}".replace(",", ".")],
        ["BPP (matriz)", "Puntos de articulación", "O(n²)", f"{n * n:,}".replace(",", "."), f"{n * n:,}".replace(",", ".")],
        ["Floyd", "Centralidad", "O(n³)", f"{n ** 3:,}".replace(",", "."), f"{n * n:,}".replace(",", ".")],
        ["Dijkstra × n", "Centralidad", "n · O(n²) = O(n³)", f"{n ** 3:,}".replace(",", "."), f"{2 * a:,}".replace(",", ".")],
    ]
    dibujar_tabla("Coste de cada implementación", f"Con n = {n} personas y a = {a} conexiones",
                  ["Programa", "Calcula", "Complejidad", "Operaciones aprox.", "Casillas en memoria"],
                  filas, "16_tabla_eficiencia.png", [(0, 0), (0, 3)])


def grafica_memoria(n, a):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    barras = ax.bar(["Listas de adyacencia", "Matriz de adyacencia"], [2 * a, n * n], color=[MARINO, GRIS], width=0.5)
    ax.bar_label(barras, labels=[f"{2 * a:,} casillas".replace(",", "."), f"{n * n:,} casillas".replace(",", ".")],
                 padding=4, weight="bold", color=TEXTO)
    ax.set_ylabel("Casillas que ocupa el grafo")
    ax.set_ylim(0, n * n * 1.15)
    ax.grid(axis="y", color="#eeeeee")
    ax.set_axisbelow(True)
    ax.text(0.5, n * n * 0.6, f"La matriz ocupa\n{n * n / (2 * a):.0f} veces más", ha="center", color=DORADO,
            weight="bold", fontsize=13)
    poner_titulo(fig, "Memoria: listas frente a matriz", f"{n} personas y {a} conexiones: el 97 % de la matriz son ceros")
    guardar(fig, "17_grafica_memoria.png")


# ================== PROGRAMA PRINCIPAL ==================

def main():
    os.chdir(CARPETA)
    os.makedirs(SALIDA, exist_ok=True)

    datos = leer_estrategias("Filtrado_Estrategias.csv")
    personas = leer_centralidad("Filtrado_Centralidad.csv")
    red = leer_red("Filtrado_DataSet_Llamadas.csv")
    total = datos["grado"]["mayor"][0]
    primeros = datos["grado"]["quien"][1:11]

    tabla_datos_red(red, total)
    grafica_contactos(red)

    tabla_resumen_estrategias(datos, total)
    tabla_grupo(datos)
    grafica_cada_estrategia(datos, total)
    grafica_todas_estrategias(datos, total)
    grafica_detenciones_necesarias(datos, total)
    grafica_impacto_detencion(datos)
    tabla_primeros_detenidos(datos)

    tabla_centralidad(personas, primeros)
    tabla_menos_centricas(personas)
    grafica_centralidad(personas, primeros)
    grafica_distribucion_centralidad(personas)

    tabla_cruce(datos, personas)

    tabla_comprobacion()
    tabla_eficiencia(total, red["conexiones"])
    grafica_memoria(total, red["conexiones"])

    print("17 imágenes guardadas en la carpeta", SALIDA)


if __name__ == "__main__":
    main()