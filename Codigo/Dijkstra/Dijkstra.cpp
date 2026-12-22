#include <iostream>
#include <iostream>
#include "Dijkstra.h"

using namespace std;

//Dijkstra: Algoritmo de caminos mínimos desde una persona (origen)  hasta todas las demás. En este caso cuanto más hablan 2 personas más cerca están
//En cada vuelta se elige a la persona más cercana al origen que falta por cerrar (la cierra) y comprueba si pasando por ella se llega antes a sus vecinos

void dijkstra(const grafos& g, int origen, vector<double>& D, vector<int>& P) {
    int n = g.numNodos();

    //Al principio no concemos nigún camino minimo asi que inicializamos todo a false
    vector<bool> S(n, false);

    D = vector<double>(n, INFINITO);    //Como no sabemos llegar a nadie le damos el valor infinito
    P = vector<int>(n, -1);     //Como nadie tiene persona anterior en su camino le ponemos el valor -1
    D[origen] = 0;  //Como estamos en el origen la distancia al origen es 0

    // En cada vuelta se añade a S una persona (la más cercana de las que faltan)
    for (int vuelta = 0; vuelta < n; vuelta++) {

        //Elegimos w (la persona más cercana al origen de las que aún no son definitivas D[w])
        int w = -1;
        for (int v = 0; v < n; v++) {
            
            //Elegimos a la peresona más cercana que no sean definitvas
            if (!S[v] && (w == -1 || D[v] < D[w])) {
                w = v;
            }
        }
        S[w] = true;    //La marcamos como definitiva

        // 2. Si w es alcanzable, mirar sus vecinos: ¿es mejor llegar a v pasando por w?
        //Si es imposible llegar a w no es necesario mirar los vecinos (solo si la red esta partida)
        if (D[w] < INFINITO) {

            //Para cada vecino se calcular el coste de la conexion
            for (size_t k = 0; k < g.vecinos(w).size(); k++) {

                int v = g.vecinos(w)[k].persona;

                //Fórmulas: 1/llamadas
                double coste = 1.0 / g.vecinos(w)[k].llamadas;   // Cuantas más llamadas más fuerte es la conexión y más cerca están

                //Si aún no es definitivo y si sale más barato que antes
                if (!S[v] && D[w] + coste < D[v]) {
                    //Apuntamos el nuevo precio y actualizamos
                    D[v] = D[w] + coste;
                    P[v] = w;            
                }
            }
        }
    }
}

//Cuando termina la primera función solo sabemos quien va antes de cada persona no guarda el camino entero para esto srive esta función
void camino(const grafos& g, const vector<int>& P, int origen, int destino) {

    //Usamos recursividad para formar el camino mientra que el destino no sea el origen y que haya una persona anterior
    if (destino != origen && P[destino] != -1) {
        camino(g, P, origen, P[destino]);
    }

    //Escribimos la persona
    cout << g.codigoDe(destino) << " ";
}