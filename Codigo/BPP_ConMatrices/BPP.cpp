#include <algorithm>
#include "BPP.h"

using namespace std;

// BPP (función auxiliar de puntosArticulacion): algoritmo de búsqueda primero en profundidad.
// Busca los puntos de articulación (personas que al quitarlas parten la red), saltándose a los detenidos.
// Es recursiva: baja por un vecino hasta el fondo y, cuando no puede seguir, vuelve atrás.
void bppArticulacion(const grafos& g, int v, int padre, int& contador, vector<int>& nbpp, vector<int>& bajo, vector<bool>& esArticulacion) {

    // 1. Numerar v en orden de visita
    contador++;
    nbpp[v] = contador;
    bajo[v] = nbpp[v];        // de momento, lo más arriba que alcanza v es él mismo
    int hijos = 0;            // hijos de v en el árbol de la BPP

    //Por cada vecino w de v
    for (size_t k = 0; k < g.vecinos(v).size(); k++) {
        int w = g.vecinos(v)[k].persona;
         // Los detenidos no cuentan para el recorrido
        if (!g.estaEliminado(w)){

            if (nbpp[w] == 0) {
                //w no está visitado(nbpp = 0)->arco del árbol, w es hijo de v            
                hijos++;
                
                // Llamada recursiva: se visita w y todo lo que cuelga de él. Cuando vuelve, bajo[w] ya está calculado
                bppArticulacion(g, w, v, contador, nbpp, bajo, esArticulacion);

                // bajo[y] siendo y hijo de v si el hijo llega más arriba, v también puede llegar a través de él
                bajo[v] = min(bajo[v], bajo[w]);

                // Regla para los que no son raíz: si w no puede subir por encima de v sin pasar por v, quitar v separa a w de los de arriba
                if (padre != -1 && bajo[w] >= nbpp[v])
                    esArticulacion[v] = true;
            }else if (w != padre) {
                // w ya visitado y no es el padre->arco de retroceso. Es un camino alternativo (un atajo) hacia alguien de más arriba.
                // Paso 2 (parte "nbpp[z] siendo (v, z) un arco de retroceso")
                bajo[v] = min(bajo[v], nbpp[w]);
            }
                // w es el padre->es la arista por la que hemos llegado, no es un atajo, así que no se hace nada.
        }
    }

    // Regla para la raíz: si tiene más de un hijo, esos hijos solo están conectados entre sí a través de ella -> es punto de articulación
    if (padre == -1 && hijos > 1)
        esArticulacion[v] = true;
}

// Función principal: prepara los vectores nbpp y bajo y lanza bppArticulacion.
// Devuelve los índices de las personas que son punto de articulación.
vector<int> puntosArticulacion(const grafos& g) {
    int n = g.numNodos();
    vector<int> nbpp(n, 0);           // nbpp[v] = 0 significa "no visitado"
    vector<int> bajo(n, 0);
    vector<bool> esArticulacion(n, false);      //nadie es articulacion al principio
    int contador = 0;                           //el primer visitado recibira el 1

    // Una BPP por cada grupo, la red puede estar partida en varios trozos, y cada persona no visitada (y no detenida) es la raíz de un árbol nuevo
    for (int v = 0; v < n; v++)
        if (nbpp[v] == 0 && !g.estaEliminado(v))
            bppArticulacion(g, v, -1, contador, nbpp, bajo, esArticulacion);   // -1 = es raíz

    // Pasar de casilla a true a una lista de índices
    vector<int> resultado;
    for (int v = 0; v < n; v++)
        if (esArticulacion[v]) resultado.push_back(v);
    return resultado;
}