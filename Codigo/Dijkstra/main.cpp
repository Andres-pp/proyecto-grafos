#include <iostream>
#include <fstream>
#include <iomanip> 
#include <string>
#include <vector>
#include "grafos.h"
#include "Dijkstra.h"

using namespace std;

const string Datos_filtrados = "Filtrado_DataSet_Llamadas.csv";
const string Resultado = "Resultados_Dijkstra.txt";

int main() {

    //Cargamos la red completa
    grafos g;

    //Error en el caso de que no se pueda abrir el fichero
    if (!g.cargarCSV(Datos_filtrados)) {
        cout << "No se ha podido abrir " << Datos_filtrados << endl;
        return 1;
    }
    int n = g.numNodos();

    //Fichero donde se guarda la suma de distancias de cada persona
    ofstream salida(Resultado);

    salida << fixed << setprecision(6); //Hacemos que tenga máximo 6 números la distancia

    //Guardamos la persona más céntrica (la que tiene menor suma de distancias al resto)
    int masCentrica = -1;
    double menorSuma = INFINITO;

    //Lanzamos un Dijkstra desde cada persona, así obtenemos las distancias entre todas las parejas
    for (int i = 0; i < n; i++) {
        vector<double> D;
        vector<int> P;
        dijkstra(g, i, D, P);

        //Sumamos las distancias de i a todos los demás. Cuanto menor sea la suma, más cerca está de todos (más céntrica)
        double suma = 0;
        for (int j = 0; j < n; j++) {
            //Solo se suman las personas a las que se puede llegar
            if (D[j] < INFINITO) suma += D[j];
        }

        //Guardamos la suma de esta persona en el fichero
        salida << "Persona: " << g.codigoDe(i) << "   Suma de distancias: " << suma << "\n";

        //Si es la menor suma hasta ahora, esta persona es la más céntrica de momento
        if (suma < menorSuma) {
            menorSuma = suma;
            masCentrica = i;
        }
    }

    //Mostramos la persona más céntrica
    salida << fixed << setprecision(6); //Hacemos que tenga máximo 6 números la distancia
    cout << "Numero de personas: " << n << endl;
    cout << "Persona mas centrica: " << g.codigoDe(masCentrica) << " (suma de distancias " << menorSuma << ")" << endl;

    //Obtenemos la distancia entre parejas pero esta vez solo de la más centrica
    vector<double> D;
    vector<int> P;
    dijkstra(g, masCentrica, D, P);

    //Buscamos la persona más lejana que tenga la  mayor distancia (de las que se puede llegar)
    int lejana = masCentrica;
    for (int j = 0; j < n; j++) {
        if (D[j] < INFINITO && D[j] > D[lejana]) lejana = j;
    }

    //Mostramos el camino y su coste
    cout << "Camino de " << g.codigoDe(masCentrica) << " a " << g.codigoDe(lejana) << ": ";
    camino(g, P, masCentrica, lejana);
    cout << "  (coste " << D[lejana] << ")" << endl;

    cout << "Resultados guardados en " << Resultado << endl;
    return 0;
}