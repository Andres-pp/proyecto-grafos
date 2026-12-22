#ifndef _BPP_h_
#define _BPP_h_

#include <vector>
#include "grafos.h"

using namespace std;

// Función auxiliar
void bppArticulacion(const grafos& g, int v, int padre, int& contador, vector<int>& nbpp, vector<int>& bajo, vector<bool>& esArticulacion);

vector<int> puntosArticulacion(const grafos& g);

#endif