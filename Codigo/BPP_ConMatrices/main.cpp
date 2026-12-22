#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <cstdlib>
#include "BPP.h"
#include "grafos.h"

using namespace std;

const string Datos_filtrados = "Filtrado_DataSet_Llamadas.csv";
const string Resultado = "Resultados_BPP_ConMatrices.txt";

//ESTRATEGIAS

// Estrategia 1: Detener a la persona con más contactos (que no este detenida anteriormente). En el caso de empate se queda con la primera que encuentra.
int elegirPorGrado(const grafos& g) {
    int elegido = -1;
    for (int i = 0; i < g.numNodos(); i++) {
        //Si no esta eliminado y tiene un mayor número de vecinos (contactos) lo seleccionamos
        if (!g.estaEliminado(i) && (elegido == -1 || g.grado(i) > g.grado(elegido))) {
            elegido = i;
        }
    }
    return elegido;
}

// Estrategia 2: Detener a un punto de articulación (intermediario). Si hay varios se elige el que más contactos tiene. Si no queda ninguno, se usa la estrategia por grado.
int elegirPorArticulacion(const grafos& g) {
    //Sacamos los puntos de articulación
    vector<int> art = puntosArticulacion(g);
    int elegido = -1;

    for (size_t k = 0; k < art.size(); k++) {
        //Si el punto de articulación tiene un mayor número de vecinos (contactos) lo seleccionamos
        if (elegido == -1 || g.grado(art[k]) > g.grado(elegido)) {
            elegido = art[k];
        }
    }

    //Si no hay ningun punto de articulación seguimos la estrategia 1
    if (elegido == -1) {
        elegido = elegirPorGrado(g);
    }
    return elegido;
}

// Estrategia 3: Al azar
int elegirAlAzar(const grafos& g) {
    int elegido = rand() % g.numNodos();  // número aleatorio entre 0 y numNodos - 1

    //Mientras que el que hemos elegido este detenido seguimos generando número hasta que haya uno que no lo este
    while (g.estaEliminado(elegido)) {
        elegido = rand() % g.numNodos();
    }

    return elegido;
}

//SIMULACIÓN

//Seleccionamos una estrategia y detiene a la banda persona a persona e indica cuanto que queda de ella después de cada detención
int simular(const string& estrategia, ofstream& salida) {

    // Cada estrategia empieza con la red entera: se carga de nuevo el fichero
    grafos g;
    g.cargarCSV(Datos_filtrados);
    int n = g.numNodos();

    //Comenzamos con nadie detenido
    int mayor = g.tamanoMayorComponente();
    salida << "Estrategia: " << estrategia << "   Número de detenidos: 0" << "   Grupo más grande conectado: "<<mayor << "   Detenido: Nadie"<< "\n";

    int mitad = -1;   //Guarda cuantas detenciones seran necesarias para reducir la banda a la mitad o menos
    int detenidos = 0;

    // Se detiene a una persona hasta que no queda nadie
    while (detenidos < n) {
        int v;

        //Seleccionamos cada estrategia
        if (estrategia == "grado") {
            v = elegirPorGrado(g);
        } else if (estrategia == "articulacion") {
            v = elegirPorArticulacion(g);
        } else {
            v = elegirAlAzar(g);
        }

        //Eliminamos a la persona elegida
        g.eliminarNodo(v);
        detenidos++;    //Incrementamos el número de detenidos
        mayor = g.tamanoMayorComponente();  //Comprobamos cual es el grupo más grande conectado

         salida << "Estrategia: " << estrategia << "   Número de detenidos: "<< detenidos << "   Grupo más grande conectado: "<< mayor << "   Detenido: "<< g.codigoDe(v) << "\n";

        //Comprueba si con este número de detenciones la banda ha reducido su número a la mitad
        if (mitad == -1 && mayor <= n / 2) {
            //Si es asi guarda el número de detenidos que han hecho falta
            mitad = detenidos;
        }
    }
    return mitad;
}


int main() {
    
    //Cargamos la red completa
    grafos g;

    //Error en el caso de que no se pueda abrir el fichero
    if (!g.cargarCSV(Datos_filtrados)) {
        cout << "No se ha podido abrir " << Datos_filtrados << endl;
        return 1;
    }

    //Calculamos cuantas conexiones tiene la red
    int sumaGrados = 0;
    for (int i = 0; i < g.numNodos(); i++) sumaGrados += g.grado(i);

    //Datos básicos de la red
    cout << "Número de personas: " << g.numNodos() << endl;
    cout << "Número de conexiones: " << sumaGrados / 2 << endl;   // Cada conexión esta en 2 lista asi que en realidad son la mitad
    cout << "Grupo mas grande: " << g.tamanoMayorComponente() << endl;

     //Calculamos puntos de articulación
    vector<int> articulacion = puntosArticulacion(g);

    cout << "Puntos de articulacion (" << articulacion.size() << "):";
    for (size_t k = 0; k < articulacion.size(); k++){
        cout << " " << g.codigoDe(articulacion[k]);
    }   
    cout << endl;

    //Simulamos las detenciones con cada estrategia
    ofstream salida(Resultado);
    cout << "Detenciones para dejar la banda en la mitad o menos:" << endl;
    cout << "Por grado:" << endl;
    cout << simular("grado", salida) << endl;
    cout << "Por articulacion:" << endl;
    cout << simular("articulacion", salida) << endl;
    cout << "Al azar:"<<endl;
    cout << simular("azar", salida) << endl;

    salida.close();
    cout << endl << "Resultados guardados en " << Resultado << endl;
    return 0;
}
