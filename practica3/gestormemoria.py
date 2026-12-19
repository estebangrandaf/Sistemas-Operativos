import sys
from algoritmos import leer_fichero, simular, guardar_particiones
from grafica import mostrar_grafica


def mostrar_menu(fichero):
    print("\n--- GESTOR DE MEMORIA ---")
    print(f"Fichero de entrada: {fichero}")
    print("1. Peor hueco (Worst Fit)")
    print("2. Mejor hueco (Best Fit)")
    print("3. Cambiar fichero de entrada")
    print("0. Salir")


def ejecutar(fichero, tipo):
    try:
        procesos = leer_fichero(fichero)
    except FileNotFoundError:
        print(f"No se encuentra el archivo '{fichero}'.")
        return

    if not procesos:
        print("El fichero no contiene procesos validos.")
        return

    historial = simular(procesos, tipo)
    guardar_particiones("particiones.txt", historial)

    nombre = "Peor hueco" if tipo == "peor" else "Mejor hueco"
    print(f"\nResultado ({nombre}) guardado en particiones.txt:\n")
    for t, particiones in historial:
        bloques = [f"[{p.inicio} {p.estado} {p.tamano}]" for p in particiones]
        print(f"{t} " + " ".join(bloques))

    mostrar_grafica(historial, nombre)


def main():
    fichero = sys.argv[1] if len(sys.argv) > 1 else "SO.txt"

    while True:
        mostrar_menu(fichero)
        opcion = input("Elige una opcion: ").strip()

        if opcion == "1":
            ejecutar(fichero, "peor")
        elif opcion == "2":
            ejecutar(fichero, "mejor")
        elif opcion == "3":
            fichero = input("Nombre del fichero: ").strip()
        elif opcion == "0":
            print("Saliendo...")
            break
        else:
            print("Opcion no valida.")


if __name__ == "__main__":
    main()