#include <iostream>     
#include <fstream>     
#include <string>       
#include <vector>     
#include "grafos.h"    
#include "Floyd.h"   

using namespace std;

// nombres de los ficheros: el de entrada (lo genera el Python) y el de salida
const string Datos_filtrados = "Filtrado_DataSet_Llamadas.csv";
const string Resultado = "Resultados_Floyd.txt";

int main() {

    // se crea el grafo vacío y se carga la red completa desde el fichero
    // cargarCSV devuelve false si no ha podido abrir el fichero, el ! lo invierte, así que el if entra en ese caso
    grafos g;
    if (!g.cargarCSV(Datos_filtrados)) {
        cout << "No se ha podido abrir " << Datos_filtrados << endl;   
        return 1;                         
    }

    // Número de personas de la red
    int n = g.numNodos();

    // Floyd: caminos mínimos entre todas las parejas de personas a la vez
    vector<vector<double>> C = matrizCostes(g);   // matriz de costes construida a partir del grafo
    vector<vector<double>> D;                     // se declaran vacías, floyd las rellena
    vector<vector<int>> P;
    floyd(C, D, P);                               // al terminar, D y P contienen el resultado

    // centralidad: la persona más céntrica es la que tiene menor suma de distancias a todas las demas
    // ofstream abre (o crea) el fichero de salida para escribir en él
    ofstream salida(Resultado);
    salida.precision(6);         // numero de decimales que se escriben
    salida << fixed;             // fixed, escribir siempre esos 6 decimales, para poder comparar con Dijkstra

    int masCentrica = -1;        // índice de la persona más céntrica (-1 = todavía ninguna)
    double mejorSuma = INFINITO; // menor suma encontrada; empieza en INFINITO para que la primera persona siempre la mejore

    // Para cada persona i se suman sus distancias a todas las demás (la fila i de D)
    for (int i = 0; i < n; i++) {
        double suma = 0;
        for (int j = 0; j < n; j++)
            suma += D[i][j];  

        salida << "Persona: " << g.codigoDe(i) << "   Suma de distancias: " << suma << "\n";

        // Si esta suma es la menor encontrada hasta ahora, i pasa a ser la persona más céntrica
        if (suma < mejorSuma) {
            mejorSuma = suma;
            masCentrica = i;
        }
    }
    salida.close();              // se cierra el fichero: se termina de guardar todo lo escrito

    cout << "Numero de personas: " << n << endl;
    cout << "Persona mas céntrica: " << g.codigoDe(masCentrica) << " (suma de distancias " << mejorSuma << ")" << endl;

    // recuperación de un camino minimo con la matriz P
    // ejemplo de camino: desde la persona mas centrica hasta la persona mas alejada de ella.
    // se busca el maximo de la fila masCentrica de D
    int lejos = 0;
    for (int j = 0; j < n; j++)
        if (D[masCentrica][j] > D[masCentrica][lejos]) lejos = j;

    // camino completo escribe(i), camino(i, j), escribe(j)
    cout << "Camino de " << g.codigoDe(masCentrica) << " a " << g.codigoDe(lejos) << ": "
        << g.codigoDe(masCentrica) << " ";                  // escribe(i)
    camino(g, P, masCentrica, lejos);                       // camino(i, j): los intermedios
    cout << g.codigoDe(lejos) << "   (coste " << D[masCentrica][lejos] << ")" << endl;   // escribe(j)

    cout << "Resultados guardados en " << Resultado << endl;
    return 0;             
}