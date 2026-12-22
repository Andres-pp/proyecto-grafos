#ifndef _Floyd_h_
#define _Floyd_h_

#include <vector>
#include "grafos.h"

using namespace std;

// infinito = coste entre dos personas que no han hablado nunca.
// basta con que sea mucho mayor que cualquier camino real (los costes son 1/llamadas <= 1)
const double INFINITO = 1e9; //1 000 000 000

// construye la matriz de costes C: C[i][j] = 1/llamadas si i y j han hablado, INFINITO si no, 0 en la diagonal
vector<vector<double>> matrizCostes(const grafos& g);

// algoritmo de Floyd -> D = coste del camino mínimo entre cada pareja, P = nodo intermedio
void floyd(const vector<vector<double>>& C, vector<vector<double>>& D, vector<vector<int>>& P);

// escribe los nodos intermedios del camino mínimo de i a j (recursiva, como en las transparencias)
void camino(const grafos& g, const vector<vector<int>>& P, int i, int j);

#endif