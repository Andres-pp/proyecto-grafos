# -*- coding: utf-8 -*-
# Ciudad_red.py
# Dibujo de la red de la Operación Caviar como una ciudad en 3D (punto 6 del trabajo).
#
# - Cada persona es un monigote en un cruce de calles.
# - Cada conexión (llamadas entre dos personas) es un cable de teléfono entre sus postes.
# - Al detener a alguien llega un furgón, dos agentes se lo llevan y queda un cono de pruebas.
# - Cada grupo conectado tiene un color. El grupo más grande es naranja; los aislados, gris.
#
# El script está en su propia carpeta (Dibujo_ciudad) y lee los resultados de las otras cinco:
#   - Detenciones: ../BPP/Resultados_BPP.txt, ../BPA/Resultados_BPA.txt y ../BPP_ConMatrices/Resultados_BPP.txt
#   - Centralidad: ../Floyd/Resultados_Floyd.txt y ../Dijkstra/Resultados_Dijkstra.txt
# Con los botones de la segunda fila se elige de qué programa salen los datos.
# Al arrancar se comparan los ficheros entre sí (BPP, BPA y Matrices deben dar lo mismo; Floyd y Dijkstra también).
#
# El orden de las detenciones NO se calcula aquí: se lee del fichero de resultados (lo genera el C++).
# Python solo dibuja. En cada paso se comprueba que el grupo más grande del dibujo
# coincide con el número que escribió el programa en C++.
#
# Uso:
#   python3 Ciudad_red.py            -> abre la ciudad (ventana interactiva)
#   python3 Ciudad_red.py --fotos    -> genera las imágenes de la carpeta imagenes/ y se cierra
#
# Controles: clic izquierdo = mover, clic derecho (o Ctrl + clic) = girar, rueda = acercar.
# Teclas: 1 = grado, 2 = articulación, 3 = azar, 4 = centralidad, espacio = detener 1, d = detener 5,
#         r = reiniciar.
#
# Modo "Centralidad" (Floyd / Dijkstra): cada persona se colorea según su suma de distancias, que se lee de
# ../Floyd/Resultados_Floyd.txt o ../Dijkstra/Resultados_Dijkstra.txt. Dorado = más céntrica.
# Se marca el camino más corto desde la persona más céntrica (por defecto, hasta la más lejana;
# al hacer clic en una persona, hasta ella). El camino se calcula con networkx solo para dibujarlo,
# y se comprueba que las sumas de distancias coinciden con las del programa en C++.

import os
import re
import sys
import math

import networkx as nx
from PIL import Image, ImageDraw, ImageFont
from ursina import *
from ursina.shaders import unlit_shader
from panda3d.core import Filename

# ---------------------------------------------------------------------------
# CONFIGURACIÓN (para cambiar el aspecto sin tocar la lógica)
# ---------------------------------------------------------------------------
# Las aristas son las mismas en todas las carpetas: se usa la primera que tenga el fichero filtrado
FICHEROS_ARISTAS = [os.path.join("..", carpeta, "Filtrado_DataSet_Llamadas.csv")
                    for carpeta in ("BPP", "BPA", "BPP_ConMatrices", "Floyd", "Dijkstra")]
PROGRAMAS_DETENCIONES = {"BPP": os.path.join("..", "BPP", "Resultados_BPP.txt"),
                         "BPA": os.path.join("..", "BPA", "Resultados_BPA.txt"),
                         "Matrices": os.path.join("..", "BPP_ConMatrices", "Resultados_BPP_ConMatrices.txt")}
PROGRAMAS_CENTRALIDAD = {"Floyd": os.path.join("..", "Floyd", "Resultados_Floyd.txt"),
                         "Dijkstra": os.path.join("..", "Dijkstra", "Resultados_Dijkstra.txt")}
CARPETA_IMAGENES = "imagenes"

COLUMNAS, FILAS = 15, 12        # cruces de calles donde se coloca a la gente (15 x 12 = 180 >= 110)
TAM_MANZANA = 4                 # distancia entre dos cruces
ANCHO_ACERA = 2.4               # lo que ocupa cada manzana (el resto es calle)

COLOR_GRUPOS = ["#E8743B", "#2E86C1", "#3FA34D", "#8E5CC2", "#E0B12A", "#2CA6A4", "#D4537E", "#6E8B3D"]
COLOR_AISLADO = "#8F8F8F"
COLOR_CENTRALIDAD = ["#FFD24A", "#E8743B", "#8E4A9E", "#2A3D7A"]   # de más céntrica a más lejana
COLOR_CAMINO = "#FFF27A"
COLOR_CABLE_APAGADO = "#6B6470"
COLOR_EDIFICIOS = ["#E6D6C0", "#D3BBA0", "#B9B6C8", "#EDE0D0", "#C9A890", "#A7A9BC", "#E2C3A5"]
COLOR_SUELO = "#4A4650"
COLOR_ACERA = "#9A9597"
COLOR_PARQUE = "#6F8F4A"
COLOR_ARBOL = "#3E6A35"
COLOR_POSTE = "#5A3D26"
COLOR_LUZ_SOL = (1.0, 0.72, 0.48)     # luz del sol (naranja)
COLOR_AMBIENTE = (0.48, 0.42, 0.55)   # luz que llega de todas partes (malva)
DIRECCION_SOL = (0.85, -0.5, 0.3)     # hacia dónde va la luz (sol bajo: sombras largas)
COLOR_SOMBRA = (0.12, 0.05, 0.18, 0.38)
NIEBLA = (70, 150)                    # distancia a la que empieza y termina la niebla
CIELO = ["#2F3D6E", "#B9667A", "#F29A62", "#FFCF8A"]   # de arriba a abajo (atardecer)

VELOCIDAD_ANIMACION = 1.0       # 2.0 = el doble de rápido
SENTIDO_GIRO_HORIZONTAL = -1
SENTIDO_GIRO_VERTICAL = 1
TAMANO_VENTANA = (1280, 760)


# Sombreado propio y muy sencillo (luz del sol + luz ambiente + niebla). Funciona en cualquier
# tarjeta gráfica; no usa sombras reales, las sombras se pintan en el suelo (ver construir_ciudad).
sombreado = Shader(language=Shader.GLSL, vertex="""
#version 140
uniform mat4 p3d_ModelViewProjectionMatrix;
uniform mat4 p3d_ModelMatrix;
in vec4 p3d_Vertex;
in vec3 p3d_Normal;
in vec4 p3d_Color;
in vec2 p3d_MultiTexCoord0;
out vec2 uv;
out vec3 normal_mundo;
out vec3 pos_mundo;
out vec4 color_vertice;
void main() {
    gl_Position = p3d_ModelViewProjectionMatrix * p3d_Vertex;
    uv = p3d_MultiTexCoord0;
    normal_mundo = mat3(p3d_ModelMatrix) * p3d_Normal;
    pos_mundo = (p3d_ModelMatrix * p3d_Vertex).xyz;
    color_vertice = p3d_Color;
}
""", fragment="""
#version 140
uniform sampler2D p3d_Texture0;
uniform vec4 p3d_ColorScale;
uniform vec3 sol_dir;
uniform vec3 sol_color;
uniform vec3 ambiente;
uniform vec3 niebla_color;
uniform vec2 niebla;
uniform vec3 camara_pos;
in vec2 uv;
in vec3 normal_mundo;
in vec3 pos_mundo;
in vec4 color_vertice;
out vec4 color_final;
void main() {
    vec4 c = texture(p3d_Texture0, uv) * p3d_ColorScale * color_vertice;
    float luz = 0.5;
    if (length(normal_mundo) > 0.1) luz = max(dot(normalize(normal_mundo), -normalize(sol_dir)), 0.0);
    c.rgb *= ambiente + sol_color * luz;
    float t = clamp((distance(pos_mundo, camara_pos) - niebla.x) / (niebla.y - niebla.x), 0.0, 1.0);
    c.rgb = mix(c.rgb, niebla_color, t);
    color_final = c;
}
""", default_input={"sol_dir": Vec3(*DIRECCION_SOL), "sol_color": Vec3(*COLOR_LUZ_SOL),
                    "ambiente": Vec3(*COLOR_AMBIENTE), "niebla_color": Vec3(0.91, 0.63, 0.44),
                    "niebla": Vec2(*NIEBLA), "camara_pos": Vec3(0, 0, 0)})
sombreado.continuous_input["camara_pos"] = lambda: camera.world_position


# Modelos con normales (las necesita el sombreado para saber hacia dónde mira cada cara)
def cil(resolucion=8, radio=0.5, start=0, height=1, direction=(0, 1, 0)):
    m = Cylinder(resolucion, radio, start=start, height=height, direction=direction)
    m.generate_normals(smooth=True)
    return m


def cono(resolucion=8):
    m = Cone(resolucion)
    m.generate_normals(smooth=False)
    return m


# ---------------------------------------------------------------------------
# 1. LECTURA DE DATOS
# ---------------------------------------------------------------------------

# Leemos las aristas. En el fichero cada llamada es dirigida (a llama a b), pero el grafo
# es NO dirigido: si hay a->b y b->a se suman en una sola arista.
def leer_aristas(nombre_fichero):
    aristas = {}
    with open(nombre_fichero, "r", encoding="utf-8-sig") as archivo:
        next(archivo)  # saltamos la cabecera
        for linea in archivo:
            datos = linea.strip().split(",")
            if len(datos) < 3:
                continue
            a, b, veces = int(datos[0]), int(datos[1]), int(datos[2])
            clave = (min(a, b), max(a, b))
            aristas[clave] = aristas.get(clave, 0) + veces
    return aristas


# Leemos Resultados_BPP.txt. De cada estrategia sacamos el orden en que se detiene a la gente
# y el tamaño del grupo más grande después de cada detención (para comprobar el dibujo).
def leer_resultados(nombre_fichero):
    orden = {}
    tamanos = {}
    patron = re.compile(r"Estrategia:\s*(\w+).*?detenidos:\s*(\d+).*?conectado:\s*(\d+).*?Detenido:\s*(\w+)")
    with open(nombre_fichero, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            m = patron.search(linea)
            if not m:
                continue
            estrategia, mayor, detenido = m.group(1), int(m.group(3)), m.group(4)
            orden.setdefault(estrategia, [])
            tamanos.setdefault(estrategia, []).append(mayor)
            if detenido != "Nadie":
                orden[estrategia].append(int(detenido))
    return orden, tamanos


# Leemos la centralidad que calculó el C++ (Floyd o Dijkstra): "Persona: X   Suma de distancias: Y"
def leer_centralidad(nombre_fichero):
    suma = {}
    patron = re.compile(r"Persona:\s*(\d+)\s+Suma de distancias:\s*([\d.]+)")
    with open(nombre_fichero, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            m = patron.search(linea)
            if m:
                suma[int(m.group(1))] = float(m.group(2))
    return suma


# Montamos el grafo con networkx (solo para colocar a la gente y colorear los grupos)
def construir_grafo(aristas):
    G = nx.Graph()
    for (a, b), veces in aristas.items():
        G.add_edge(a, b, llamadas=veces)
    return G


# Colocamos a cada persona en un cruce de la ciudad. Primero calculamos una posición "natural"
# con Kamada-Kawai (los que están conectados quedan cerca). Es determinista: siempre sale igual.
# Después encajamos a cada persona en el cruce libre más cercano, empezando por los que más
# contactos tienen (así los importantes quedan en su sitio y los demás alrededor).
def colocar_en_ciudad(G):
    pos = nx.kamada_kawai_layout(G, weight=None)
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    libres = sorted((c, f) for c in range(COLUMNAS) for f in range(FILAS))
    cruce = {}
    for persona in sorted(G.nodes, key=lambda n: (-G.degree(n), n)):
        x = (pos[persona][0] - min(xs)) / (max(xs) - min(xs)) * (COLUMNAS - 1)
        y = (pos[persona][1] - min(ys)) / (max(ys) - min(ys)) * (FILAS - 1)
        mejor = min(libres, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)
        libres.remove(mejor)
        cruce[persona] = mejor
    return cruce


# Grupos conectados (componentes conexas) que quedan tras quitar a los detenidos,
# ordenados de mayor a menor
def grupos_conectados(G, detenidos):
    H = G.subgraph([n for n in G.nodes if n not in detenidos])
    return sorted((sorted(c) for c in nx.connected_components(H)), key=lambda c: (-len(c), c[0]))


# Pasamos de cruce (columna, fila) a coordenadas de la escena
def coord_x(columna):
    return (columna - (COLUMNAS - 1) / 2) * TAM_MANZANA


def coord_z(fila):
    return (fila - (FILAS - 1) / 2) * TAM_MANZANA


# ---------------------------------------------------------------------------
# 2. PIEZAS DE LA ESCENA
# ---------------------------------------------------------------------------

def degradado_cielo():
    img = Image.new("RGB", (4, 256))
    paradas = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in CIELO]
    for y in range(256):
        t = y / 255 * (len(paradas) - 1)
        i = min(int(t), len(paradas) - 2)
        f = t - i
        col = tuple(int(paradas[i][k] * (1 - f) + paradas[i + 1][k] * f) for k in range(3))
        for x in range(4):
            img.putpixel((x, 255 - y), col)   # la textura del cielo va de abajo (0) a arriba
    return Texture(img)


# Construimos la ciudad: suelo, aceras, edificios y parques. Como no cambia nunca,
# juntamos todas las piezas en un único modelo (combine) para que vaya más rápido.
def construir_ciudad():
    aleatorio = __import__("random").Random(7)   # semilla fija: la ciudad siempre es la misma
    ciudad = Entity()
    sombras = []
    for mx in range(-2, COLUMNAS + 1):
        for mz in range(-2, FILAS + 1):
            cx = coord_x(mx) + TAM_MANZANA / 2
            cz = coord_z(mz) + TAM_MANZANA / 2
            Entity(parent=ciudad, model="cube", color=color.hex(COLOR_ACERA),
                   position=(cx, 0.06, cz), scale=(ANCHO_ACERA, 0.12, ANCHO_ACERA))
            if aleatorio.random() < 0.13:   # parque con cuatro árboles
                Entity(parent=ciudad, model="cube", color=color.hex(COLOR_PARQUE),
                       position=(cx, 0.08, cz), scale=(ANCHO_ACERA * 0.94, 0.14, ANCHO_ACERA * 0.94))
                for t in range(4):
                    Entity(parent=ciudad, model=cono(8), color=color.hex(COLOR_ARBOL),
                           position=(cx - 0.55 + (t % 2) * 1.1, 0.15, cz - 0.55 + (t // 2) * 1.1),
                           scale=(0.6, 0.9, 0.6))
                continue
            for q in range(4):              # hasta cuatro edificios por manzana
                if aleatorio.random() < 0.2:
                    continue
                alto = 0.6 + aleatorio.random() * aleatorio.random() * 3.4
                bx, bz = cx - 0.55 + (q % 2) * 1.1, cz - 0.55 + (q // 2) * 1.1
                Entity(parent=ciudad, model="cube", color=color.hex(aleatorio.choice(COLOR_EDIFICIOS)),
                       position=(bx, 0.12 + alto / 2, bz), scale=(0.95, alto, 0.95))
                sombras.append((bx, bz, 0.95, alto + 0.12))
    ciudad.combine(include_normals=True)
    ciudad.shader = sombreado
    suelo = Entity(model="plane", scale=220, color=color.hex(COLOR_SUELO), shader=sombreado)
    Entity(model=malla_sombras(sombras), color=color.rgba(*COLOR_SOMBRA), shader=unlit_shader, y=0.13,
           double_sided=True)
    return ciudad, suelo


# Sombras "pintadas": la sombra de un edificio en el suelo es el polígono que forman su base
# y su base desplazada en la dirección del sol (más lejos cuanto más alto es el edificio)
def envolvente(puntos):   # envolvente convexa (algoritmo de la cadena monótona)
    puntos = sorted(set(puntos))
    def giro(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    abajo, arriba = [], []
    for p in puntos:
        while len(abajo) >= 2 and giro(abajo[-2], abajo[-1], p) <= 0:
            abajo.pop()
        abajo.append(p)
    for p in reversed(puntos):
        while len(arriba) >= 2 and giro(arriba[-2], arriba[-1], p) <= 0:
            arriba.pop()
        arriba.append(p)
    return abajo[:-1] + arriba[:-1]


def malla_sombras(cajas):
    dx, dy, dz = DIRECCION_SOL
    vertices = []
    for x, z, lado, alto in cajas:
        h = lado / 2
        base = [(x - h, z - h), (x + h, z - h), (x + h, z + h), (x - h, z + h)]
        movida = [(px + dx / -dy * alto, pz + dz / -dy * alto) for px, pz in base]
        poli = envolvente(base + movida)
        for i in range(1, len(poli) - 1):   # triángulos en abanico
            for px, pz in (poli[0], poli[i + 1], poli[i]):
                vertices.append(Vec3(px, 0, pz))
    return Mesh(vertices=vertices, mode="triangle")


# Un monigote: piernas, cuerpo, brazos y cabeza. Las piernas y los brazos giran desde arriba
# (cadera y hombro) para poder animarlos al andar.
def crear_figura(color_cuerpo, color_piernas, color_piel, padre=scene):
    figura = Entity(parent=padre)
    figura.piernas = [Entity(parent=figura, model=cil(8, 0.07, start=-0.45, height=0.45),
                             color=color_piernas, position=(dx, 0.45, 0)) for dx in (-0.08, 0.08)]
    figura.cuerpo = Entity(parent=figura, model=cil(12, 0.2, height=0.55), color=color_cuerpo, y=0.45)
    figura.brazos = [Entity(parent=figura, model=cil(8, 0.055, start=-0.42, height=0.42),
                            color=color_cuerpo, position=(dx, 0.95, 0), rotation_z=rz)
                     for dx, rz in ((-0.22, -10), (0.22, 10))]
    figura.cabeza = Entity(parent=figura, model="sphere", color=color_piel, y=1.12, scale=0.3)
    return figura


def pose_andar(figura, fase, amplitud=30):
    s = math.sin(fase) * amplitud
    figura.piernas[0].rotation_x, figura.piernas[1].rotation_x = s, -s
    figura.brazos[0].rotation_x, figura.brazos[1].rotation_x = -s * 0.8, s * 0.8


def pose_esposado(figura, t):
    for brazo, lado in zip(figura.brazos, (-1, 1)):
        brazo.rotation_x = -40 * t
        brazo.rotation_z = lado * (10 - 20 * t)


class Persona:
    def __init__(self, codigo, columna, fila, contactos, es_jefe):
        self.codigo = codigo
        self.es_jefe = es_jefe
        self.escala = min(2.2, 0.85 + 0.19 * math.sqrt(contactos))
        self.raiz = Entity(position=(coord_x(columna), 0, coord_z(fila)))
        self.sitio = Entity(parent=self.raiz, z=0.4)    # donde está de pie (borde de la calle)

        # anillo de color en el suelo (sin luz para que el color se vea siempre vivo)
        self.anillo = Entity(parent=self.sitio, model=cil(24, 0.5, height=0.04), y=0.02,
                             scale=(self.escala * 0.8, 1, self.escala * 0.8), shader=unlit_shader)

        # sombra alargada en el suelo, hacia el lado contrario al sol
        Entity(parent=self.raiz, model=Circle(20), color=color.rgba(*COLOR_SOMBRA), shader=unlit_shader,
               rotation_x=90, y=0.05, position=(DIRECCION_SOL[0] * 0.9 * self.escala, 0.05,
                                                0.4 + DIRECCION_SOL[2] * 0.9 * self.escala),
               rotation_y=math.degrees(math.atan2(DIRECCION_SOL[0], DIRECCION_SOL[2])),
               scale=(0.55 * self.escala, 2.2 * self.escala))
        cuerpo = color.hex("#1B1B1F") if es_jefe else color.hex(COLOR_GRUPOS[0])
        self.figura = crear_figura(cuerpo, color.hex("#2A2A30"), color.hex("#F1C9A5"), padre=self.sitio)
        self.corbata = None
        if es_jefe:   # los puntos de articulación: traje negro, sombrero con cinta dorada y corbata
            Entity(parent=self.figura, model=cil(16, 0.25, height=0.03), color=color.hex("#111111"), y=1.23)
            Entity(parent=self.figura, model=cil(14, 0.15, height=0.16), color=color.hex("#111111"), y=1.25)
            Entity(parent=self.figura, model=cil(14, 0.165, height=0.04), color=color.hex("#D4A62A"), y=1.27)
            self.corbata = Entity(parent=self.figura, model="cube", scale=(0.07, 0.3, 0.02), position=(0, 0.78, 0.2))
        else:         # el resto: pelo
            Entity(parent=self.figura, model="sphere", color=color.hex("#3A2A1E"), y=1.16, scale=(0.31, 0.22, 0.31))
        self.figura.scale = self.escala

        # etiqueta con su número (dorada para los jefes)
        self.etiqueta = Text(str(codigo), parent=self.sitio, billboard=True, origin=(0, 0),
                             y=1.7 * self.escala + 0.5, scale=8 if es_jefe else 6,
                             color=color.hex("#FFD75E") if es_jefe else color.white,
                             background=True)
        if self.etiqueta.background:
            self.etiqueta.background.color = color.rgba(0.27, 0.2, 0.04, 0.9) if es_jefe else color.rgba(0.12, 0.12, 0.12, 0.8)

        # poste de teléfono en la esquina de la acera
        Entity(parent=self.raiz, model=cil(8, 0.07, height=4.6), color=color.hex(COLOR_POSTE), position=(0.88, 0, 0.88))
        Entity(parent=self.raiz, model="cube", color=color.hex(COLOR_POSTE), position=(0.88, 4.45, 0.88), scale=(0.9, 0.07, 0.07))
        self.punta_poste = self.raiz.position + Vec3(0.88, 4.45, 0.88)

        # lo que queda cuando se lo llevan: círculo de tiza y cono amarillo de pruebas con su número
        self.marcador = Entity(parent=self.sitio, enabled=False)
        Entity(parent=self.marcador, model=Circle(40, mode="line", thickness=3), color=color.hex("#F4F1EA"),
               rotation_x=90, y=0.03, scale=0.95, shader=unlit_shader)
        Entity(parent=self.marcador, model=cono(4), color=color.hex("#F2C21B"), scale=(0.45, 0.45, 0.45), y=0.02)
        Text(str(codigo), parent=self.marcador, billboard=True, origin=(0, 0), y=0.75, scale=6,
             color=color.black, background=True).background.color = color.hex("#F2C21B")

        # caja invisible para poder hacer clic en la persona (modo centralidad)
        self.zona = Entity(parent=self.sitio, model="cube", collider="box", visible=False,
                           scale=(0.9 * self.escala, 1.6 * self.escala, 0.9 * self.escala), y=0.8 * self.escala)
        self.zona.codigo = codigo

        self.detenido = False
        self.reiniciar()

    def poner_color(self, c):
        self.anillo.color = c
        if self.es_jefe:
            self.corbata.color = c
        else:
            self.figura.cuerpo.color = c
            for brazo in self.figura.brazos:
                brazo.color = c

    def reiniciar(self):
        self.detenido = False
        f = self.figura
        f.enabled = True
        f.position, f.rotation_y, f.scale = Vec3(0, 0, 0), 0, self.escala
        pose_andar(f, 0, 0)
        pose_esposado(f, 0)
        self.anillo.enabled = True
        self.etiqueta.enabled = True
        self.marcador.enabled = False
        self.marcador.scale = 1

    def quitar(self):   # estado final de un detenido (sin animación)
        self.detenido = True
        self.figura.enabled = False
        self.anillo.enabled = False
        self.etiqueta.enabled = False
        self.marcador.enabled = True
        self.marcador.scale = 1


def crear_agente():
    agente = crear_figura(color.hex("#1F3A70"), color.hex("#14213D"), color.hex("#E7B994"))
    Entity(parent=agente, model=cil(14, 0.17, height=0.1), color=color.hex("#14213D"), y=1.2)  # gorra
    Entity(parent=agente, model="cube", color=color.hex("#111111"), position=(0, 1.21, 0.14), scale=(0.2, 0.02, 0.12))
    Entity(parent=agente, model="cube", color=color.hex("#D4A62A"), position=(-0.08, 0.85, 0.2), scale=(0.06, 0.06, 0.02))
    agente.scale = 1.1
    agente.enabled = False
    return agente


def crear_furgon():
    furgon = Entity()
    furgon.carroceria = Entity(parent=furgon)
    c = furgon.carroceria
    Entity(parent=c, model="cube", color=color.hex("#F2F2F2"), y=0.68, scale=(2.0, 0.85, 0.8))
    Entity(parent=c, model="cube", color=color.hex("#1F3A70"), y=0.6, scale=(2.02, 0.16, 0.82))
    Entity(parent=c, model="cube", color=color.hex("#223344"), position=(-1.0, 0.86, 0), scale=(0.04, 0.32, 0.68))
    Entity(parent=c, model="cube", color=color.hex("#223344"), position=(-0.6, 0.88, 0), scale=(0.5, 0.28, 0.82))
    Entity(parent=c, model="cube", color=color.hex("#222222"), position=(-0.55, 1.13, 0), scale=(0.5, 0.06, 0.5))
    furgon.luz_roja = Entity(parent=c, model="cube", color=color.red, position=(-0.55, 1.21, -0.12), scale=(0.22, 0.1, 0.2), shader=unlit_shader)
    furgon.luz_azul = Entity(parent=c, model="cube", color=color.azure, position=(-0.55, 1.21, 0.12), scale=(0.22, 0.1, 0.2), shader=unlit_shader)
    for fx in (-0.62, 0.62):
        for fz in (-0.4, 0.4):
            Entity(parent=furgon, model=cil(14, 0.18, start=-0.06, height=0.12, direction=(0, 0, 1)),
                   color=color.hex("#111111"), position=(fx, 0.18, fz))
    return furgon


# ---------------------------------------------------------------------------
# 3. ARRESTOS ANIMADOS
# ---------------------------------------------------------------------------
def suave_fin(t):  return 1 - (1 - t) ** 3
def suave_ini(t):  return t ** 3
def suave(t):      return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def mirar_hacia(e, desde, hacia):
    e.rotation_y = math.degrees(math.atan2(hacia.x - desde.x, hacia.z - desde.z))


def andar(e, desde, hacia, t, fase):
    e.position = lerp(desde, hacia, t)
    mirar_hacia(e, desde, hacia)
    pose_andar(e, fase)


class Arresto:
    # Fases: 0 llega el furgón, 1 bajan los agentes, 2 lo esposan, 3 lo llevan al furgón,
    #        4 entran, 5 el furgón se va
    def __init__(self, persona):
        self.p = persona
        self.fase, self.t, self.reloj = 0, 0.0, 0.0
        self.donde = persona.sitio.world_position
        self.carril = persona.raiz.z - 0.4
        self.parada = self.donde.x + 1.9
        self.salida = self.parada + 22
        self.furgon = crear_furgon()
        self.furgon.position = (self.salida, 0, self.carril)
        self.agentes = [crear_agente(), crear_agente()]
        self.puerta = Vec3(self.parada - 0.2, 0, self.carril + 0.55)
        self.junto = [Vec3(self.donde.x - 0.45, 0, self.donde.z), Vec3(self.donde.x + 0.45, 0, self.donde.z)]
        self.terminado = False

    def avanzar(self, segundos, duracion):
        self.t = min(1, self.t + segundos / duracion)
        return self.t >= 1

    def actualizar(self, dt):
        dt *= VELOCIDAD_ANIMACION
        self.reloj += dt
        encendida = int(self.reloj * 6) % 2 == 0
        self.furgon.luz_roja.color = color.red if encendida else color.hex("#401010")
        self.furgon.luz_azul.color = color.hex("#101840") if encendida else color.azure
        p, f = self.p, self.p.figura
        puertas = [self.puerta, self.puerta + Vec3(0.4, 0, 0)]

        if self.fase == 0:      # el furgón llega frenando
            fin = self.avanzar(dt, 1.4)
            self.furgon.x = self.salida + (self.parada - self.salida) * suave_fin(self.t)
            if fin:
                self.fase, self.t = 1, 0
                for a, pos in zip(self.agentes, puertas):
                    a.enabled, a.position = True, pos
        elif self.fase == 1:    # los agentes van hacia el sospechoso
            fin = self.avanzar(dt, 1.0)
            for i, a in enumerate(self.agentes):
                andar(a, puertas[i], self.junto[i], suave(self.t), self.t * 14 + i * math.pi)
            mirar_hacia(f, self.donde, self.puerta)
            f.rotation_y *= self.t
            if fin:
                self.fase, self.t = 2, 0
                for a in self.agentes:
                    pose_andar(a, 0, 0)
        elif self.fase == 2:    # lo esposan
            fin = self.avanzar(dt, 0.6)
            pose_esposado(f, self.t)
            self.agentes[0].rotation_y, self.agentes[1].rotation_y = 90, -90
            if fin:
                self.fase, self.t = 3, 0
        elif self.fase == 3:    # lo llevan hasta el furgón; en su sitio aparece el cono de pruebas
            fin = self.avanzar(dt, 1.2)
            e, fase = suave(self.t), self.t * 16
            for i, a in enumerate(self.agentes):
                andar(a, self.junto[i], puertas[i], e, fase + i * math.pi)
            destino = self.puerta + Vec3(0.2, 0, 0) - self.donde
            f.position = destino * e
            mirar_hacia(f, Vec3(0, 0, 0), destino)
            f.piernas[0].rotation_x, f.piernas[1].rotation_x = math.sin(fase) * 22, -math.sin(fase) * 22
            if self.t > 0.15 and not p.marcador.enabled:
                p.marcador.enabled, p.marcador.scale = True, 0.01
                p.anillo.enabled = p.etiqueta.enabled = False
            if p.marcador.enabled:
                p.marcador.scale = min(1, p.marcador.scale_x + dt * 3)
            if fin:
                self.fase, self.t = 4, 0
        elif self.fase == 4:    # entran en el furgón
            fin = self.avanzar(dt, 0.4)
            for a in self.agentes:
                a.scale = 1.1 * (1 - self.t) + 0.001
                a.z = self.puerta.z - 0.4 * self.t
            f.scale = p.escala * (1 - self.t) + 0.001
            if fin:
                for a in self.agentes:
                    a.enabled = False
                f.enabled = False
                self.fase, self.t = 5, 0
        elif self.fase == 5:    # el furgón se va acelerando
            fin = self.avanzar(dt, 1.5)
            self.furgon.x = self.parada - 26 * suave_ini(self.t)
            if fin:
                self.borrar()
                p.quitar()
                self.terminado = True

    def borrar(self):
        destroy(self.furgon)
        for a in self.agentes:
            destroy(a)


# ---------------------------------------------------------------------------
# 4. CÁMARA TIPO MAPA
# ---------------------------------------------------------------------------
class CamaraMapa:
    def __init__(self):
        self.objetivo = Vec3(0, 0, 0)
        self.dist, self.giro, self.inclinacion = 62.0, 30.0, 49.0      # grados
        self.dist_obj, self.giro_obj, self.incl_obj = self.dist, self.giro, self.inclinacion
        self.ancla = None
        self.colocar()

    def colocar(self):
        inc, gir = math.radians(self.inclinacion), math.radians(self.giro)
        o = self.objetivo
        camera.position = (o.x + self.dist * math.cos(inc) * math.sin(gir),
                           self.dist * math.sin(inc),
                           o.z - self.dist * math.cos(inc) * math.cos(gir))
        camera.look_at(o)

    # Punto del suelo (y = 0) que hay debajo del ratón
    def punto_suelo(self):
        tan_h = math.tan(math.radians(camera.fov) / 2)          # fov horizontal
        aspecto = window.aspect_ratio
        dx = mouse.x / (aspecto / 2) * tan_h
        dy = mouse.y / 0.5 * tan_h / aspecto
        direccion = camera.forward + camera.right * dx + camera.up * dy
        if direccion.y >= -1e-4:
            return None
        t = -camera.world_position.y / direccion.y
        return camera.world_position + direccion * t

    def limitar(self):
        self.objetivo.x = clamp(self.objetivo.x, -34, 34)
        self.objetivo.z = clamp(self.objetivo.z, -28, 28)

    def entrada(self, tecla):
        if mouse.hovered_entity and isinstance(mouse.hovered_entity, Button):
            return
        if tecla == "left mouse down" and not held_keys["control"]:
            self.ancla = self.punto_suelo()
        elif tecla == "left mouse up":
            self.ancla = None
        elif tecla in ("scroll up", "scroll down"):
            factor = 0.88 if tecla == "scroll up" else 1 / 0.88
            nueva = clamp(self.dist_obj * factor, 6, 95)
            punto = self.punto_suelo()
            if punto is not None:   # acercamos hacia donde apunta el ratón
                self.objetivo += (punto - self.objetivo) * (1 - nueva / self.dist_obj)
                self.objetivo.y = 0
                self.limitar()
            self.dist_obj = nueva

    def actualizar(self):
        girando = mouse.right or (mouse.left and held_keys["control"])
        if girando:
            self.giro_obj += SENTIDO_GIRO_HORIZONTAL * mouse.velocity[0] * 220
            self.incl_obj = clamp(self.incl_obj - SENTIDO_GIRO_VERTICAL * mouse.velocity[1] * 160, 17, 86)
        a = min(1, time.dt * 12)
        self.dist += (self.dist_obj - self.dist) * a
        self.giro += (self.giro_obj - self.giro) * a
        self.inclinacion += (self.incl_obj - self.inclinacion) * a
        self.colocar()
        if mouse.left and self.ancla is not None and not held_keys["control"]:
            ahora = self.punto_suelo()
            if ahora is not None:   # el punto agarrado se queda debajo del ratón
                self.objetivo += self.ancla - ahora
                self.objetivo.y = 0
                self.limitar()
                self.colocar()


# ---------------------------------------------------------------------------
# 5. LA SIMULACIÓN DIBUJADA
# ---------------------------------------------------------------------------
class Simulacion:
    # detenciones = {programa: (orden, tamaños, fichero)}   centralidades = {programa: (suma, fichero)}
    def __init__(self, G, cruce, jefes, detenciones, centralidades):
        self.G = G
        self.detenciones, self.centralidades = detenciones, centralidades
        self.programa = "BPP" if "BPP" in detenciones else next(iter(detenciones))
        self.orden, self.tamanos, self.fichero_resultados = detenciones[self.programa]
        self.personas = {n: Persona(n, *cruce[n], G.degree(n), n in jefes) for n in G.nodes}

        # cables: se construyen una vez; luego solo se cambia su color o se ocultan
        self.cables = []
        for a, b, datos in G.edges(data=True):
            p1, p2 = self.personas[a].punta_poste, self.personas[b].punta_poste
            largo = distance(p1, p2)
            medio = (p1 + p2) / 2 - Vec3(0, 0.5 + largo * 0.04, 0)
            tramos = max(6, int(largo))
            camino = [((1 - t) ** 2) * p1 + 2 * (1 - t) * t * medio + (t ** 2) * p2
                      for t in (i / tramos for i in range(tramos + 1))]
            grosor = 0.035 + 0.014 * math.log2(datos["llamadas"] + 1)
            cable = Entity(model=Pipe(base_shape=Circle(5), path=camino, thicknesses=[grosor], cap_ends=False),
                           shader=unlit_shader)
            cable.extremos = (a, b)
            cable.puntos, cable.grosor = camino, grosor
            self.cables.append(cable)
        self.cable_de = {frozenset(c.extremos): c for c in self.cables}

        self.estrategia, self.k = "grado", 0
        self.modo = "detenciones"         # o "centralidad"
        self.arrestos = []
        self.destacados = []              # piezas que se dibujan solo en el modo centralidad
        self.suma = None                  # suma de distancias de cada persona (del C++)
        if centralidades:
            # Mismo coste que en el C++: cuantas más llamadas, más cerca (coste = 1 / llamadas).
            # Los caminos se calculan aquí solo para dibujarlos.
            self.G_coste = nx.Graph()
            for a, b, datos in G.edges(data=True):
                self.G_coste.add_edge(a, b, coste=1 / datos["llamadas"])
            self.distancias = dict(nx.all_pairs_dijkstra_path_length(self.G_coste, weight="coste"))
            self.programa_centralidad = "Floyd" if "Floyd" in centralidades else next(iter(centralidades))
            self.preparar_centralidad(*centralidades[self.programa_centralidad])
        self.aplicar(animar=False)

    def detenidos(self):
        return self.orden[self.estrategia][:self.k]

    # Coloreamos según los grupos que quedan y lanzamos los arrestos nuevos
    def aplicar(self, animar=True):
        detenidos = set(self.detenidos())
        grupos = grupos_conectados(self.G, detenidos)
        color_de = {}
        siguiente = 0
        for g in grupos:
            if len(g) == 1:
                c = color.hex(COLOR_AISLADO)
            else:
                c = color.hex(COLOR_GRUPOS[siguiente % len(COLOR_GRUPOS)])
                siguiente += 1
            for n in g:
                color_de[n] = c
        for n, p in self.personas.items():
            if n in detenidos:
                if not p.detenido:
                    p.detenido = True
                    if animar:
                        self.arrestos.append(Arresto(p))
                    else:
                        p.quitar()
            else:
                p.poner_color(color_de[n])
        for cable in self.cables:
            a, b = cable.extremos
            cable.enabled = a not in detenidos and b not in detenidos
            if cable.enabled:
                cable.color = color_de[a]

        # Comprobación con el programa en C++
        mayor = len(grupos[0]) if grupos else 0
        esperado = self.tamanos[self.estrategia][self.k]
        if mayor != esperado:
            print(f"AVISO: con {self.k} detenidos el dibujo da {mayor} y {corto(self.fichero_resultados)} dice {esperado}")
        self.ultimo = (mayor, esperado, len(grupos))
        return self.ultimo

    def detener(self, cuantos):
        if self.modo == "centralidad":    # si estábamos viendo la centralidad, volvemos a las detenciones
            self.cambiar(self.estrategia)
        self.k = min(len(self.orden[self.estrategia]), self.k + cuantos)
        return self.aplicar()

    def limpiar(self):
        for arresto in self.arrestos:
            arresto.borrar()
        self.arrestos.clear()
        for e in self.destacados:
            destroy(e)
        self.destacados.clear()
        for p in self.personas.values():
            p.reiniciar()

    def cambiar(self, estrategia, k=0, animar=True):
        self.limpiar()
        self.modo = "detenciones"
        self.estrategia, self.k = estrategia, k
        return self.aplicar(animar=animar)

    # --- Modo centralidad (Floyd / Dijkstra) ---------------------------------
    # Elegir de qué programa salen las detenciones (BPP, BPA o Matrices)
    def usar_programa(self, nombre):
        self.programa = nombre
        self.orden, self.tamanos, self.fichero_resultados = self.detenciones[nombre]
        return self.cambiar(self.estrategia)

    # Elegir de qué programa sale la centralidad (Floyd o Dijkstra)
    def usar_centralidad(self, nombre):
        self.programa_centralidad = nombre
        self.preparar_centralidad(*self.centralidades[nombre])
        self.mostrar_centralidad()

    def preparar_centralidad(self, suma, fichero):
        self.suma, self.fichero_centralidad = suma, fichero
        # Comprobación: la suma de distancias de cada persona tiene que coincidir con la del C++
        self.dif_maxima = max(abs(sum(self.distancias[n].values()) - suma.get(n, float("inf"))) for n in self.G.nodes)
        if self.dif_maxima > 1e-3:
            print(f"AVISO: las sumas de distancias no coinciden con {fichero} (diferencia {self.dif_maxima})")
        self.central = min(suma, key=suma.get)
        self.lejana = max(self.distancias[self.central], key=self.distancias[self.central].get)

    # Color según el puesto en el ranking de centralidad (1.º = dorado, último = azul).
    # Usamos el puesto y no el valor porque casi todos tienen sumas parecidas y unos pocos muy grandes.
    def color_centralidad(self, n):
        ranking = sorted(self.suma, key=self.suma.get)
        t = ranking.index(n) / (len(ranking) - 1) * (len(COLOR_CENTRALIDAD) - 1)
        i = min(int(t), len(COLOR_CENTRALIDAD) - 2)
        return lerp(color.hex(COLOR_CENTRALIDAD[i]), color.hex(COLOR_CENTRALIDAD[i + 1]), t - i)

    def mostrar_centralidad(self, destino=None):
        self.limpiar()
        self.modo = "centralidad"
        self.destino = destino if destino is not None else self.lejana
        self.camino = nx.dijkstra_path(self.G_coste, self.central, self.destino, weight="coste")
        for n, p in self.personas.items():
            p.poner_color(self.color_centralidad(n))
        for cable in self.cables:
            cable.enabled = True
            cable.color = color.hex(COLOR_CABLE_APAGADO)
        # el camino: cables más gruesos y brillantes
        for a, b in zip(self.camino, self.camino[1:]):
            c = self.cable_de[frozenset((a, b))]
            self.destacados.append(Entity(model=Pipe(base_shape=Circle(6), path=c.puntos, thicknesses=[c.grosor * 2.4 + 0.08],
                                                     cap_ends=False), color=color.hex(COLOR_CAMINO), shader=unlit_shader))
        # un haz de luz sobre la persona más céntrica y un anillo sobre el destino
        centro = self.personas[self.central].sitio.world_position
        self.destacados.append(Entity(model=cil(24, 0.9, height=16), position=centro, shader=unlit_shader,
                                      color=color.rgba(1, 0.85, 0.3, 0.25), double_sided=True))
        fin = self.personas[self.destino].sitio.world_position
        self.destacados.append(Entity(model=Circle(40, mode="line", thickness=4), rotation_x=90, position=fin + Vec3(0, 0.06, 0),
                                      scale=2.2, color=color.hex(COLOR_CAMINO), shader=unlit_shader))

    def actualizar(self, dt):
        for arresto in list(self.arrestos):
            arresto.actualizar(dt)
            if arresto.terminado:
                self.arrestos.remove(arresto)


NOMBRES = {"grado": "Por grado", "articulacion": "Por articulación", "azar": "Al azar"}


# "../BPA/Resultados_BPA.txt" -> "BPA/Resultados_BPA.txt"
def corto(fichero):
    return os.path.basename(os.path.dirname(fichero)) + "/" + os.path.basename(fichero)


def texto_centralidad(sim):
    marca = ("coincide con " + corto(sim.fichero_centralidad)) if sim.dif_maxima <= 1e-3 \
        else "NO coincide con " + corto(sim.fichero_centralidad)
    return (f"Centralidad ({sim.programa_centralidad}, coste = 1/llamadas)   ·   Más céntrica: {sim.central} "
            f"(suma {sim.suma[sim.central]:.2f})   ·   Camino {sim.central} a {sim.destino}: "
            f"{' - '.join(map(str, sim.camino))} (coste {sim.distancias[sim.central][sim.destino]:.3f})   ·   {marca}\n"
            f"Dorado = más céntrica, azul = más lejos   ·   haz clic en una persona para ver su camino")


def texto_estado(sim, resultado):
    mayor, esperado, grupos = resultado
    marca = f"coincide con {corto(sim.fichero_resultados)}" if mayor == esperado \
        else f"NO coincide con {corto(sim.fichero_resultados)} ({esperado})"
    return (f"{NOMBRES[sim.estrategia]} ({sim.programa})   ·   Detenidos: {sim.k}   ·   Grupo mayor: {mayor} de "
            f"{sim.G.number_of_nodes()}   ·   Grupos: {grupos}   ·   {marca}")


# ---------------------------------------------------------------------------
# 6. MODO FOTOS (imágenes para la memoria y el README)
# ---------------------------------------------------------------------------
def fuente(tamano):
    for nombre in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(nombre, tamano)
        except OSError:
            pass
    return ImageFont.load_default()


def montar_vinetas(capturas, sim, nombre_salida):
    # capturas[(estrategia, k)] = (ruta, grupo mayor)
    estrategias = ["grado", "azar"]
    pasos = sorted({k for (_, k) in capturas})
    ejemplo = Image.open(next(iter(capturas.values()))[0])
    ancho, alto = ejemplo.size[0] // 2, ejemplo.size[1] // 2
    margen_izq, margen_sup = 170, 60
    lienzo = Image.new("RGB", (margen_izq + ancho * len(pasos), margen_sup + (alto + 50) * len(estrategias)), "white")
    d = ImageDraw.Draw(lienzo)
    for j, k in enumerate(pasos):
        d.text((margen_izq + j * ancho + ancho // 2, 30), f"{k} detenidos", fill="black", font=fuente(30), anchor="mm")
    for i, e in enumerate(estrategias):
        y = margen_sup + i * (alto + 50)
        d.text((15, y + alto // 2), NOMBRES[e], fill="black", font=fuente(28), anchor="lm")
        for j, k in enumerate(pasos):
            ruta, mayor = capturas[(e, k)]
            lienzo.paste(Image.open(ruta).resize((ancho, alto)), (margen_izq + j * ancho, y))
            d.text((margen_izq + j * ancho + ancho // 2, y + alto + 25), f"grupo mayor: {mayor} de 110",
                   fill="#333333", font=fuente(24), anchor="mm")
    lienzo.save(nombre_salida)


def montar_gif(fotogramas, nombre_salida):
    imagenes = []
    for ruta_g, ruta_a, k, mayor_g, mayor_a in fotogramas:
        g, a = Image.open(ruta_g), Image.open(ruta_a)
        w, h = g.size[0] // 3, g.size[1] // 3
        lienzo = Image.new("RGB", (w * 2 + 10, h + 50), "white")
        lienzo.paste(g.resize((w, h)), (0, 50))
        lienzo.paste(a.resize((w, h)), (w + 10, 50))
        d = ImageDraw.Draw(lienzo)
        d.text((w // 2, 25), f"Por grado · {k} detenidos · grupo mayor {mayor_g}", fill="black", font=fuente(16), anchor="mm")
        d.text((w + 10 + w // 2, 25), f"Al azar · {k} detenidos · grupo mayor {mayor_a}", fill="black", font=fuente(16), anchor="mm")
        imagenes.append(lienzo.convert("P", palette=Image.ADAPTIVE))
    duraciones = [1500] + [700] * (len(imagenes) - 2) + [2500]
    imagenes[0].save(nombre_salida, save_all=True, append_images=imagenes[1:], duration=duraciones, loop=0)


def programa_fotos(sim, camara, ui):
    # Lista de tareas: para cada estado, colocar la red, esperar 2 fotogramas y hacer la captura
    os.makedirs(CARPETA_IMAGENES, exist_ok=True)
    tmp = os.path.join(CARPETA_IMAGENES, "_tmp")
    os.makedirs(tmp, exist_ok=True)
    for e in ui:
        e.enabled = False
    camara.objetivo, camara.dist, camara.giro, camara.inclinacion = Vec3(0, 0, 1), 58, 30, 60
    camara.dist_obj, camara.giro_obj, camara.incl_obj = camara.dist, camara.giro, camara.inclinacion
    camara.colocar()

    estados = [(e, k) for e in ("grado", "azar") for k in (0, 5, 10)]
    estados += [(e, k) for k in range(0, 21) for e in ("grado", "azar")]
    capturas, mayores = {}, {}

    def ruta(e, k):
        return os.path.join(tmp, f"{e}_{k:03d}.png")

    def pasos():
        for e, k in estados:
            if (e, k) in mayores:
                continue
            mayores[(e, k)] = sim.cambiar(e, k, animar=False)[0]
            yield
            yield
            base.win.saveScreenshot(Filename(os.path.abspath(ruta(e, k))))
            print(f"Captura: {e}, {k} detenidos")
            yield
        for e in ("grado", "azar"):
            for k in (0, 5, 10):
                Image.open(ruta(e, k)).save(os.path.join(CARPETA_IMAGENES, f"ciudad_{e}_{k:02d}.png"))
                capturas[(e, k)] = (ruta(e, k), mayores[(e, k)])
        montar_vinetas(capturas, sim, os.path.join(CARPETA_IMAGENES, "ciudad_vinetas.png"))
        if sim.suma is not None:
            sim.mostrar_centralidad()
            yield
            yield
            base.win.saveScreenshot(Filename(os.path.abspath(os.path.join(CARPETA_IMAGENES, "ciudad_centralidad.png"))))
            print("Captura: centralidad")
            yield
        montar_gif([(ruta("grado", k), ruta("azar", k), k, mayores[("grado", k)], mayores[("azar", k)])
                    for k in range(0, 21)], os.path.join(CARPETA_IMAGENES, "ciudad_grado_vs_azar.gif"))
        for f in os.listdir(tmp):
            os.remove(os.path.join(tmp, f))
        os.rmdir(tmp)
        print(f"Imágenes guardadas en la carpeta {CARPETA_IMAGENES}/")
        application.quit()
        yield

    return pasos()


# Comprobamos que los programas que hacen lo mismo dan lo mismo
def comparar_programas(detenciones, centralidades):
    nombres = list(detenciones)
    if len(nombres) > 1:
        primero = detenciones[nombres[0]]
        iguales = all(detenciones[n][0] == primero[0] and detenciones[n][1] == primero[1] for n in nombres[1:])
        print(f"{', '.join(nombres)}: " + ("mismo orden de detenciones y mismos tamaños en las 3 estrategias"
                                           if iguales else "¡DAN RESULTADOS DISTINTOS!"))
    if len(centralidades) > 1:
        (n1, (s1, _)), (n2, (s2, _)) = list(centralidades.items())[:2]
        if set(s1) == set(s2):
            dif = max(abs(s1[n] - s2[n]) for n in s1)
            print(f"{n1} y {n2}: mismas sumas de distancias (diferencia máxima {dif:.6f})")
        else:
            print(f"{n1} y {n2}: ¡no tienen las mismas personas!")


# ---------------------------------------------------------------------------
# 7. MAIN
# ---------------------------------------------------------------------------
def main():
    modo_fotos = "--fotos" in sys.argv
    os.chdir(os.path.dirname(os.path.abspath(__file__)))   # los ficheros están junto al script

    # Leemos lo que haya: si falta el fichero de algún programa, ese programa no se podrá elegir
    fichero_aristas = next((f for f in FICHEROS_ARISTAS if os.path.exists(f)), None)
    detenciones = {nombre: (*leer_resultados(f), f) for nombre, f in PROGRAMAS_DETENCIONES.items() if os.path.exists(f)}
    centralidades = {nombre: (leer_centralidad(f), f) for nombre, f in PROGRAMAS_CENTRALIDAD.items() if os.path.exists(f)}
    if fichero_aristas is None or not detenciones:
        print("Faltan los resultados del C++. Ejecuta antes, por ejemplo en la carpeta BPP:\n"
              "  python3 \"Filtrado informacion.py\"\n  make\n  ./a.out")
        sys.exit(1)
    for nombre, f in list(PROGRAMAS_DETENCIONES.items()) + list(PROGRAMAS_CENTRALIDAD.items()):
        print(f"  {nombre:9s} {'leído' if os.path.exists(f) else 'no encontrado (ejecuta ese programa para usarlo)'}: {f}")
    comparar_programas(detenciones, centralidades)

    aristas = leer_aristas(fichero_aristas)
    G = construir_grafo(aristas)
    jefes = set(nx.articulation_points(G))
    cruce = colocar_en_ciudad(G)
    print(f"Personas: {G.number_of_nodes()}   Conexiones: {G.number_of_edges()}   "
          f"Puntos de articulación: {len(jefes)} {sorted(jefes)}")

    app = Ursina(title="Operación Caviar - la red como ciudad", size=(1920, 1080) if modo_fotos else TAMANO_VENTANA,
                 development_mode=False, borderless=False, vsync=True)
    window.color = color.hex(CIELO[2])
    camera.fov = 66   # campo de visión horizontal (en grados)
    window.fps_counter.enabled = False
    window.entity_counter.enabled = False
    window.collider_counter.enabled = False
    Entity.default_shader = sombreado

    Sky(texture=degradado_cielo(), shader=unlit_shader)
    construir_ciudad()

    sim = Simulacion(G, cruce, jefes, detenciones, centralidades)
    if centralidades:
        print(f"Centralidad: la persona más céntrica es la {sim.central}")
    camara = CamaraMapa()

    # Interfaz: botones arriba, estado y ayuda abajo
    info = Text("", position=window.top_left + Vec2(0.02, -0.135), scale=0.9, color=color.white, background=True)
    ayuda = Text("Clic izquierdo: mover   ·   clic derecho (o Ctrl + clic): girar   ·   rueda: acercar   ·   "
                 "teclas 1 2 3 4, espacio, d, r", position=window.bottom_left + Vec2(0.02, 0.04), scale=0.75,
                 color=color.white, background=True)
    botones = []
    botones_programa = []   # segunda fila: de qué programa salen los datos

    def refrescar(_=None):
        info.text = texto_centralidad(sim) if sim.modo == "centralidad" else texto_estado(sim, sim.ultimo)
        for b in botones[:4]:
            activo = (sim.modo == "centralidad") if b.estrategia == "centralidad" else \
                     (sim.modo == "detenciones" and b.estrategia == sim.estrategia)
            b.color = color.hex("#C25A28") if activo else color.hex("#3A3A44")
        for b in botones_programa:
            if not b.disponible:
                b.color = color.hex("#555555")
            elif b.tipo == "detenciones":
                b.color = color.hex("#2E7D5B") if b.programa == sim.programa else color.hex("#3A3A44")
            else:
                activo = sim.modo == "centralidad" and b.programa == sim.programa_centralidad
                b.color = color.hex("#2E7D5B") if activo else color.hex("#3A3A44")

    def centralidad(destino=None):
        if sim.suma is None:
            info.text = "No se encuentra Resultados_Floyd.txt ni Resultados_Dijkstra.txt: ejecuta antes Floyd o Dijkstra (make y ./a.out)"
            return
        sim.mostrar_centralidad(destino)
        refrescar()

    def elegir(boton):
        if not boton.disponible:
            info.text = f"No se encuentra {boton.fichero}: ejecuta antes ese programa (make y ./a.out en su carpeta)"
            return
        if boton.tipo == "detenciones":
            sim.usar_programa(boton.programa)
        else:
            sim.usar_centralidad(boton.programa)
        refrescar()

    x0 = window.top_left.x + 0.02
    for i, (clave, nombre) in enumerate(NOMBRES.items()):
        b = Button(text=nombre, scale=(0.19, 0.045), origin=(-0.5, 0.5), position=(x0 + i * 0.2, 0.48), text_size=0.9)
        b.estrategia = clave
        b.on_click = (lambda c=clave: refrescar(sim.cambiar(c)))
        botones.append(b)
    b = Button(text="Centralidad", scale=(0.17, 0.045), origin=(-0.5, 0.5), position=(x0 + 0.6, 0.48), text_size=0.9)
    b.estrategia = "centralidad"
    b.on_click = lambda: centralidad()
    botones.append(b)
    for i, (nombre, accion) in enumerate((("Detener 1", lambda: refrescar(sim.detener(1))),
                                          ("Detener 5", lambda: refrescar(sim.detener(5))),
                                          ("Reiniciar", lambda: refrescar(sim.cambiar(sim.estrategia))))):
        b = Button(text=nombre, scale=(0.14, 0.045), origin=(-0.5, 0.5), position=(x0 + 0.8 + i * 0.15, 0.48),
                   color=color.hex("#24324F"), text_size=0.9)
        b.on_click = accion
        botones.append(b)

    # Segunda fila: "Detenciones de: BPP BPA Matrices"   "Centralidad de: Floyd Dijkstra"
    y2 = 0.425
    etiquetas = [Text("Detenciones de:", position=(x0, y2 - 0.008), scale=0.85, color=color.white),
                 Text("Centralidad de:", position=(x0 + 0.62, y2 - 0.008), scale=0.85, color=color.white)]
    filas = [("detenciones", PROGRAMAS_DETENCIONES, detenciones, x0 + 0.2),
             ("centralidad", PROGRAMAS_CENTRALIDAD, centralidades, x0 + 0.82)]
    for tipo, programas, disponibles, xi in filas:
        for i, (nombre, fichero) in enumerate(programas.items()):
            b = Button(text=nombre, scale=(0.12, 0.04), origin=(-0.5, 0.5), position=(xi + i * 0.13, y2), text_size=0.85)
            b.tipo, b.programa, b.fichero, b.disponible = tipo, nombre, fichero, nombre in disponibles
            b.on_click = (lambda b=b: elegir(b))
            botones_programa.append(b)
    refrescar(sim.aplicar(animar=False))

    teclas = {"1": lambda: refrescar(sim.cambiar("grado")), "2": lambda: refrescar(sim.cambiar("articulacion")),
              "3": lambda: refrescar(sim.cambiar("azar")), "space": lambda: refrescar(sim.detener(1)),
              "d": lambda: refrescar(sim.detener(5)), "r": lambda: refrescar(sim.cambiar(sim.estrategia)),
              "4": lambda: centralidad()}

    tareas = programa_fotos(sim, camara, [info, ayuda] + botones + botones_programa + etiquetas) if modo_fotos else None

    class Control(Entity):
        def input(self, tecla):
            if tareas is None:
                camara.entrada(tecla)
                if tecla in teclas:
                    teclas[tecla]()
                # en el modo centralidad, al hacer clic en una persona se dibuja su camino
                if tecla == "left mouse down" and sim.modo == "centralidad" and hasattr(mouse.hovered_entity, "codigo"):
                    centralidad(mouse.hovered_entity.codigo)

        def update(self):
            if tareas is not None:
                next(tareas, None)
                return
            camara.actualizar()
            sim.actualizar(time.dt)
            cerca = camara.dist < 30       # los números de la gente normal solo se ven de cerca
            for p in sim.personas.values():
                if not p.detenido:
                    p.etiqueta.enabled = p.es_jefe or cerca

    Control()
    app.run()


if __name__ == "__main__":
    main()
