#ifndef _BPA_h_
#define _BPA_h_

#include <vector>
#include "grafos.h"

using namespace std;

// Función auxiliar
int contarComponentesSin(const grafos& g, int saltar);

vector<int> puntosArticulacion(const grafos& g);

#endif