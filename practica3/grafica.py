import tkinter as tk
from algoritmos import MEMORIA_TOTAL

COLORES = [
    "lightblue", "lightgreen", "orange", "plum",
    "salmon", "cyan", "pink", "khaki",
    "gold", "mediumpurple"
]


def mostrar_grafica(historial, titulo):
    ventana = tk.Tk()
    ventana.title(f"Gestor de Memoria - {titulo}")
    ventana.geometry("960x720")

    margen_izq = 70
    margen_sup = 45
    ancho_mem = 820
    alto_fila = 24
    espacio_fila = 6

    colores_proc = {}
    for _, particiones in historial:
        for p in particiones:
            if not p.esta_libre() and p.estado not in colores_proc:
                colores_proc[p.estado] = COLORES[len(colores_proc) % len(COLORES)]

    marco = tk.Frame(ventana)
    marco.pack(fill=tk.BOTH, expand=True)

    scroll_y = tk.Scrollbar(marco, orient=tk.VERTICAL)
    scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

    alto_total = margen_sup + len(historial) * (alto_fila + espacio_fila) + 40
    canvas = tk.Canvas(
        marco,
        bg="white",
        yscrollcommand=scroll_y.set,
        scrollregion=(0, 0, 940, alto_total)
    )
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scroll_y.config(command=canvas.yview)

    canvas.create_text(
        margen_izq + ancho_mem / 2, 16,
        text=f"Asignacion de memoria - {titulo}",
        font=("Arial", 12, "bold")
    )

    for direccion in range(0, MEMORIA_TOTAL + 1, 200):
        x = margen_izq + (direccion / MEMORIA_TOTAL) * ancho_mem
        canvas.create_text(x, 34, text=str(direccion), font=("Arial", 8))

    for idx, (t, particiones) in enumerate(historial):
        y1 = margen_sup + idx * (alto_fila + espacio_fila)
        y2 = y1 + alto_fila

        canvas.create_text(
            margen_izq - 10, (y1 + y2) / 2,
            text=f"t = {t}",
            anchor="e",
            font=("Arial", 9, "bold")
        )

        for p in particiones:
            x1 = margen_izq + (p.inicio / MEMORIA_TOTAL) * ancho_mem
            x2 = margen_izq + ((p.inicio + p.tamano) / MEMORIA_TOTAL) * ancho_mem

            if p.esta_libre():
                color = "#E5E5E5"
                etiqueta = f"hueco ({p.tamano})" if p.tamano >= 200 else str(p.tamano)
            else:
                color = colores_proc[p.estado]
                etiqueta = f"{p.estado} ({p.tamano})" if p.tamano >= 200 else p.estado

            canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
            canvas.create_text(
                (x1 + x2) / 2, (y1 + y2) / 2,
                text=etiqueta,
                font=("Arial", 8)
            )

    ventana.mainloop()