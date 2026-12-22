#include <iostream>
#include <sstream>
#include <fstream>   
#include <queue>    
#include <algorithm> 
#include "grafos.h"

using namespace std;


//recibe el codigo real de una persona, en Caviar las personas tienen codigos salteados(1,7,89...) y los algoritmos necesitan numeros deguidos de 0.
// si la persona ya tiene numero interno lo devuelve, si es nueva lo asigna al siguiente libre y le prepara una lista de vecinas vacia.
//la apunta en indice y en codigo, le crea su lista vacia en ady y devuelve ese numero

//Traduce los codigos de caviar, que no son seguidos a array indexados por nodo, que necesitan numeros seguidos desde 0
int grafos::obtenerIndice(int cod) {
   
    //Si el codigo ya tiene indice busca cod en el map indice (usa la función find del map)
    auto it = indice.find(cod);

    // Si it es distinto del final del map, es que lo ha encontrado (el final del map se escribe: indice.end())
    if (it != indice.end()) {
        // Devuelve el índice que tiene guardado (la parte derecha: it->second)
        return it->second;
    }

    // Si el código es nuevo y no estaba. El nuevo índice es el número de nodos que hay ahora (tamaño de codigo)
    int nuevo = codigo.size();

    // Guarda en indice que el código cod tiene el índice nuevo
    indice[cod] = nuevo;

    // Añade cod al final del vector codigo (push_back)
    codigo.push_back(cod);

    // Añade una lista vacía al final de ady (push_back con {})
    ady.push_back({});

    // La persona nueva empieza sin detener
    eliminado.push_back(false);

    // Devuelve el índice nuevo
    return nuevo;
}

//Guarda dos personas que han hablado entre ellos
void grafos::anadirArista(int codA, int codB, int llamadas) {

    // Pasar los códigos reales a índices (numeros), con ObtenerIndice
    int a = obtenerIndice(codA);   // índice de codA
    int b = obtenerIndice(codB);   // índice de codB

    if (a == b) return;     // Si alguien se llama a sí mismo, no lo guardamos (no aporta nada).

    // Para cada vecino de a
    for (int k = 0; k < ady[a].size(); k++) {

        //Si la persona b esta en la lista de vecinos de a
        if (ady[a][k].persona == b) {
            // Ya existía la arista , sumar llamadas a las que había (.llamadas)
            ady[a][k].llamadas += llamadas;

            // Y lo mismo en la lista de b, buscando a.
            for (int j = 0; j < ady[b].size(); j++) {
                if (ady[b][j].persona == a) {
                    ady[b][j].llamadas += llamadas;
                }
            }
            return;   // ya está sumado, no hay que crear nada
        }
    }

    //Si no existe la arista. Añadir a la lista de a el Vecino (b, llamadas).
    ady[a].push_back({ b, llamadas });
    
    // Lo mismo en la lista de b, el Vecino (a, llamadas). Regla 1: no dirigido
    ady[b].push_back({a, llamadas });

}

// BPA: algoritmo de búsqueda primero en anchura.
// BPA desde v: cuenta cuántas personas hay en el grupo de v (los conectados con él), saltándose a los detenidos.
// Usa una cola: saca a una persona, la cuenta y mete a sus vecinos nuevos, hasta que la cola se vacía.
int grafos::bpa(int v, vector<bool>& marca) const {

    int visitados = 0;        // contador de personas del grupo
    queue<int> C;             //cola de personas pendientes de procesar

    //se empieza por v, se marca y se mete en la cola
    marca[v] = true;          // marca[v] := visitado
    C.push(v);                // InsertaCola(v, C)

    while (!C.empty()) {      // mientras NOT EsVacíaCola(C)

        //se saca el primero de la cola 
        int x = C.front();    // x := FrenteCola(C)
        C.pop();              // SuprimirCola(C)
        visitados++;          //x pertenece al grupo por lo que se suma

        // Para cada vecino de x
        for (size_t k = 0; k < ady[x].size(); k++) {
            int y = ady[x][k].persona;
                
            // Solo entra si no está visitado y no está detenido
            if (!marca[y] && !eliminado[y]) {
                // Se marca al meterlo en la cola. De esta manera nadie entra dos veces aunque tenga varios vecinos que ya estén en la cola.
                marca[y] = true;
                C.push(y);
            }
        }
    }
    // Cuando la cola esta vacia ya no queda nadie conectado por visitar
    return visitados;
}

// Lee un CSV con líneas Quien llama, A quien llama, Cuantas veces y mete cada línea en el grafo
bool grafos::cargarCSV(string nombreFichero) {

    // Abrir el fichero
    ifstream fichero(nombreFichero);   //dentro de la variable nombreFichero esta el nombre que le pase el main

    if (!fichero.is_open()) return false;       // Si no se ha podido abrir, devolver false (la función termina aquí)

    string linea;

    // Descartamos la primera línea porque solo indica qué significa cada columna, no contiene datos
    getline(fichero, linea);

    // Repetir mientras se pueda leer una línea del fichero
    while (getline(fichero, linea)) {

        // Solo se procesan las líneas que no están vacías (la última del fichero puede estarlo)
        if (!linea.empty()) {

            // Crear un stringstream a partir de la línea 
            stringstream ss(linea);  //ss contiene Quien llama, A quien llama, Cuantas veces

            string c1, c2, c3;

            // Leer cada trozo hasta la coma
            // Cada getline guarda en una variable distinta: c1, c2 y c3.
            getline(ss, c1, ',');   // c1 = Quien llama
            getline(ss, c2, ',');   // c2 = A quien llama
            getline(ss, c3, ',');   // c3 = Cuantas veces

            // Convertir los tres textos a número y añadir la arista.
            // orden de anadirArista (codA, codB, llamadas)
            anadirArista(stoi(c1), stoi(c2), stoi(c3));
        }
    }

    return true;   // se ha leído todo bien
}


//Cuando se detiene a una persona habrá que poner a true la casilla de eliminado. No se borra del grafo solo la saltan los recorridos
void grafos::eliminarNodo(int i) {
    eliminado[i] = true;
}

//Indica si una persona esta eliminada (detenida) o no
bool grafos::estaEliminado(int i) const {
    return eliminado[i];
}

// Al detener a alguien, la red se puede partir en varios grupos (personas que siguen conectadas entre sí pero no con el resto).
//Esta función devuelve el tamaño del grupo más grande, que es lo que queda de la banda. 
// Lanza una BPA desde cada persona que aún no tenga grupo (sin marcar y sin detener) y se queda con el mayor.
int grafos::tamanoMayorComponente() const {
    vector<bool> marca(numNodos(), false);   // BorraMarcas, una casilla por persona, todas a false, nadie visitado
    int mayor = 0;

    //cada persona v de la red
    for (int v = 0; v < numNodos(); v++) {

        // Si v no está visitado ni detenido, no pertenece a ningún grupo de los ya recorridos: empieza un grupo nuevo
        if (!marca[v] && !eliminado[v]) {

            // Recorremos su grupo entero, bpa devuelve cuántos tiene y de paso marca a todos sus miembros
            int tam = bpa(v, marca);

            //si es el mas grande hasta ahora entonces se guarda
            if (tam > mayor) mayor = tam;
        }
    }
    return mayor;
}