#include "BPA.h"

using namespace std;

//cuenta los grupos en vez de medir el el mayor, para quitar a alguien sin detenerlo de verdad, lo marca como visitado antes de empezar y asi bpa nunca entra
// Cuenta cuántos grupos hay en la red haciendo como si saltar no existiera (saltar = -1 para no saltar a nadie)
int contarComponentesSin(const grafos& g, int saltar) {
    vector<bool> marca(g.numNodos(), false);

    // se marca como visitado antes de empezar, y así bpa nunca entra en él
    if (saltar != -1) marca[saltar] = true;   // marcado = bpa nunca entra en él

    int num = 0;                              //numero de grupos
    for (int v = 0; v < g.numNodos(); v++) {
        if (!marca[v] && !g.estaEliminado(v)) {     //empieza un grupo nuevo
             g.bpa(v, marca);                    // recorre y marca su grupo
            num++;                            //no importa el tamaño solo contarlo
        }
    }
    return num;
}

vector<int> puntosArticulacion(const grafos& g) {
    int antes = contarComponentesSin(g, -1);
    vector<int> resultado;
    for (int v = 0; v < g.numNodos(); v++) {
        if (!g.estaEliminado(v) && contarComponentesSin(g, v) > antes) resultado.push_back(v);
    }
    return resultado;
}