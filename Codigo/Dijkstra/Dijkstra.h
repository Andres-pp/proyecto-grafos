#ifndef _Dijkstra_h_
#define _Dijkstra_h_

#include <vector>
#include <iostream>
#include "grafos.h"

using namespace std;

const double INFINITO = 1000000000.0;   // Introducimos un valor cualuiera mucho mayor que cualquier distancia real

void dijkstra(const grafos& g, int origen, vector<double>& D, vector<int>& P);
void camino(const grafos& g, const vector<int>& P, int origen, int destino);

#endif