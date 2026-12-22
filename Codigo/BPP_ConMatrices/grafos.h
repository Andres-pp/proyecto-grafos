#ifndef _grafos_h_
#define _grafos_h_
#include <vector>	//para codigo y ady
#include <map>		//para indice  
#include <string> 

using namespace std;

// Un vecino de una persona: quién es y cuántas llamadas hubo entre los dos
struct Vecino {
	int persona;    // número interno del vecino
	int llamadas;   // llamadas entre los dos
};

class grafos {
	private:
		// Los vectores necesitan posiciones seguidas desde 0, pero los códigos de las personas suelen ir salteados para solucionarlo incorporamos:
		map<int, int> indice;
		vector<int> codigo;

		vector<vector<int>> matriz;  // matriz[i][j] = llamadas entre i y j (0 si no han hablado)
		vector<bool> eliminado;   // Indica si esta detenida la persona x

	public:
		int obtenerIndice(int cod);
		void anadirArista(int codA, int codB, int llamadas);
		bool cargarCSV(string nombreFichero);

		int grado(int i) const;
		int numNodos() const { return codigo.size(); }		//Calcula cuantos nodos (personas) hay
		int codigoDe(int i) const { return codigo[i]; }		

		vector<Vecino> vecinos(int i) const;
		int bpa(int v, vector<bool>& marca) const;

		void eliminarNodo(int i);
		bool estaEliminado(int i) const;
		int tamanoMayorComponente() const;
		

};






#endif