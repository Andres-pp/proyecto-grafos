a.out: main.o grafos.o Floyd.o
	g++ main.o grafos.o Floyd.o

main.o: main.cpp grafos.h Floyd.h
	g++ -c main.cpp

grafos.o: grafos.cpp grafos.h
	g++ -c grafos.cpp

Floyd.o: Floyd.cpp Floyd.h grafos.h
	g++ -c Floyd.cpp
