a.out: main.o grafos.o BPA.o
	g++ main.o grafos.o BPA.o

grafos.o: grafos.cpp grafos.h
	g++ -c grafos.cpp

BPA.o: BPA.cpp BPA.h grafos.h
	g++ -c BPA.cpp

main.o: main.cpp BPA.h grafos.h
	g++ -c main.cpp
