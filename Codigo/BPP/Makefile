a.out: main.o grafos.o BPP.o
	g++ main.o grafos.o BPP.o

grafos.o: grafos.cpp grafos.h
	g++ -c grafos.cpp

BPP.o: BPP.cpp BPP.h grafos.h
	g++ -c BPP.cpp

main.o: main.cpp BPP.h grafos.h
	g++ -c main.cpp
