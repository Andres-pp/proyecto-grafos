#include <iostream>
#include "Floyd.h"

using namespace std;

// construye la matriz de costes C a partir de las listas de vecinos
// coste de una arista = 1/llamadas: cuantas más llamadas, más "cerca" están las dos personas
vector<vector<double>> matrizCostes(const grafos& g) {
    int n = g.numNodos();               // numero de personas de la red, la matriz será de n filas y n columnas


    // matriz n x n con todas las casillas a INFINITO (nadie conectado con nadie)
    // crea una fila de n casillas con valor INFINITO y despues ve creando n copias de esa fila.
    vector<vector<double>> C(n, vector<double>(n, INFINITO));

    //se recorre cada persona
    for (int i = 0; i < n; i++) {
        C[i][i] = 0;   // ir de una persona a sí misma no cuesta nada

        // para cada vecino de i, se apunta el coste de la arista
        for (size_t k = 0; k < g.vecinos(i).size(); k++) {
            int j = g.vecinos(i)[k].persona;        //es el vecino número k de i; .persona es su índice interno
            C[i][j] = 1.0 / g.vecinos(i)[k].llamadas;   // 1.0 y no 1 si no, la división sería entera y daría 0
        }
    }
    return C;
}

// algoritmo de Floyd. las transparencias numeran 1..n y usan P = 0 para "no hay intermedio";
// nosotros numeramos 0..n-1, así que usamos P = -1.
void floyd(const vector<vector<double>>& C, vector<vector<double>>& D, vector<vector<int>>& P) {
    int n = C.size();

    // inicialización, el mejor camino conocido es la arista directa, sin intermedios
    D = C;                                            // D := C  (la diagonal ya es 0 en C)
    // Se crea una matriz n x n de enteros con todas las casillas a -1 y se guarda en P (P := 0)
    P = vector<vector<int>>(n, vector<int>(n, -1));   // P := 0  (aquí -1)

    // en la vuelta k se permite pasar por el nodo k como intermediario
    for (int k = 0; k < n; k++)
        //para cada origen i
        for (int i = 0; i < n; i++)
            //para cada destino j
            for (int j = 0; j < n; j++)
                // Se compara el camino actual de i a j (sin pasar por k) con el que pasa por k como nodo intermedio
                if (D[i][k] + D[k][j] < D[i][j]) {
                    // el camino por k es de menor coste: se guarda su coste
                    D[i][j] = D[i][k] + D[k][j];
                    // k pasa a ser el nodo intermedio del camino de i a j
                    P[i][j] = k;                 // apuntamos por quién se pasa
                }
}

// escribe los nodos intermedios del camino de i a j (sin i ni j), con sus códigos reales
// P[i][j] = k quiere decir que el camino va i -> ... -> k -> ... -> j:
// se escribe primero el trozo de i a k, luego k, y luego el trozo de k a j
void camino(const grafos& g, const vector<vector<int>>& P, int i, int j) {
    int k = P[i][j];                        // Nodo intermedio del camino de i a j
    if (k != -1) {                          // si k = -1, i y j están unidos directamente: no hay nada que escribir
        camino(g, P, i, k);                 // llamada recursiva: intermedios entre i y k
        cout << g.codigoDe(k) << " ";       // g.codigoDe(k) pasa el índice interno al código real de Caviar
        camino(g, P, k, j);                 // llamada recursiva: intermedios entre k y j
    }
}