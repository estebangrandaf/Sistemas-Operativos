import math

MEMORIA_TOTAL = 2000
UNIDAD_MINIMA = 100


class Proceso:
    def __init__(self, nombre, llegada, mem_req, duracion):
        self.nombre = nombre
        self.llegada = llegada
        self.mem_req = mem_req
        self.mem_asig = math.ceil(mem_req / UNIDAD_MINIMA) * UNIDAD_MINIMA
        self.duracion = duracion


class Particion:
    def __init__(self, inicio, tamano, estado="hueco", fin=-1):
        self.inicio = inicio
        self.tamano = tamano
        self.estado = estado
        self.fin = fin

    def esta_libre(self):
        return self.estado == "hueco"

    def copiar(self):
        return Particion(self.inicio, self.tamano, self.estado, self.fin)


def leer_fichero(ruta):
    procesos = []
    with open(ruta, "r", encoding="utf-8") as f:
        for linea in f:
            partes = linea.strip().split()
            if len(partes) != 4:
                continue
            nombre = partes[0]
            llegada = int(partes[1])
            mem_req = int(partes[2])
            duracion = int(partes[3])
            p = Proceso(nombre, llegada, mem_req, duracion)
            if p.mem_asig <= MEMORIA_TOTAL:
                procesos.append(p)
    return procesos


def mejor_hueco(memoria, tam_necesario):
    indice = -1
    for i, part in enumerate(memoria):
        if part.esta_libre() and part.tamano >= tam_necesario:
            if indice == -1 or part.tamano < memoria[indice].tamano:
                indice = i
    return indice


def peor_hueco(memoria, tam_necesario):
    indice = -1
    for i, part in enumerate(memoria):
        if part.esta_libre() and part.tamano >= tam_necesario:
            if indice == -1 or part.tamano > memoria[indice].tamano:
                indice = i
    return indice


def unir_huecos(memoria):
    i = 0
    while i < len(memoria) - 1:
        if memoria[i].esta_libre() and memoria[i + 1].esta_libre():
            memoria[i].tamano += memoria[i + 1].tamano
            memoria.pop(i + 1)
        else:
            i += 1


def asignar_en_hueco(memoria, pos, proceso, instante):
    hueco = memoria[pos]
    sobrante = hueco.tamano - proceso.mem_asig

    nueva = Particion(hueco.inicio, proceso.mem_asig, proceso.nombre, instante + proceso.duracion)
    memoria[pos] = nueva

    if sobrante > 0:
        resto = Particion(hueco.inicio + proceso.mem_asig, sobrante, "hueco", -1)
        memoria.insert(pos + 1, resto)


def liberar_procesos(memoria, instante):
    salio_alguno = False
    for part in memoria:
        if not part.esta_libre() and part.fin == instante:
            part.estado = "hueco"
            part.fin = -1
            salio_alguno = True

    if salio_alguno:
        unir_huecos(memoria)
    return salio_alguno


def siguiente_evento(pendientes, memoria):
    tiempos = []
    if pendientes:
        tiempos.append(pendientes[0].llegada)
    for part in memoria:
        if not part.esta_libre():
            tiempos.append(part.fin)
    return min(tiempos) if tiempos else None


def simular(procesos, tipo_algoritmo):
    pendientes = sorted(procesos, key=lambda p: p.llegada)
    memoria = [Particion(0, MEMORIA_TOTAL)]
    espera = []
    historial = []

    buscar = mejor_hueco if tipo_algoritmo == "mejor" else peor_hueco

    while pendientes or espera or any(not p.esta_libre() for p in memoria):
        t = siguiente_evento(pendientes, memoria)
        if t is None:
            break

        cambio = liberar_procesos(memoria, t)

        while pendientes and pendientes[0].llegada == t:
            espera.append(pendientes.pop(0))

        i = 0
        while i < len(espera):
            pos = buscar(memoria, espera[i].mem_asig)
            if pos != -1:
                asignar_en_hueco(memoria, pos, espera[i], t)
                espera.pop(i)
                cambio = True
            else:
                i += 1

        if cambio:
            copia = [p.copiar() for p in memoria]
            historial.append((t, copia))

    return historial


def guardar_particiones(ruta_salida, historial):
    with open(ruta_salida, "w", encoding="utf-8") as f:
        for t, particiones in historial:
            bloques = [f"[{p.inicio} {p.estado} {p.tamano}]" for p in particiones]
            f.write(f"{t} " + " ".join(bloques) + "\n")