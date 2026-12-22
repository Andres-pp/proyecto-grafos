a.out: main.o grafos.o Dijkstra.o
	g++ main.o grafos.o Dijkstra.o

grafos.o: grafos.cpp grafos.h
	g++ -c grafos.cpp

Dijkstra.o: Dijkstra.cpp Dijkstra.h grafos.h
	g++ -c Dijkstra.cpp

main.o: main.cpp Dijkstra.h grafos.h
	g++ -c main.cpp
