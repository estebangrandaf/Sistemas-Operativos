#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <arpa/inet.h>
#include <sys/socket.h>

#define IP_SERVIDOR "127.0.0.1"
#define PUERTO 9999
#define TAM_BLOQUE 1024
#define ARCHIVO_DESTINO "Google_recibido.html"

// Funcion auxiliar para centralizar el manejo de errores
void error_fatal(const char *mensaje) {
    perror(mensaje);
    exit(EXIT_FAILURE);
}

// Crea el socket y establece la conexion TCP con el servidor
int conectar_al_servidor(const char *ip, int puerto) {
    int sock_cliente;
    struct sockaddr_in dir_servidor;

    sock_cliente = socket(AF_INET, SOCK_STREAM, 0);
    if (sock_cliente < 0) {
        error_fatal("Error al crear el socket del cliente");
    }

    memset(&dir_servidor, 0, sizeof(dir_servidor));
    dir_servidor.sin_family = AF_INET;
    dir_servidor.sin_port = htons(puerto);

    if (inet_pton(AF_INET, ip, &dir_servidor.sin_addr) <= 0) {
        close(sock_cliente);
        error_fatal("Direccion IP invalida");
    }

    if (connect(sock_cliente, (struct sockaddr *)&dir_servidor, sizeof(dir_servidor)) < 0) {
        close(sock_cliente);
        error_fatal("Error al conectar con el servidor");
    }

    return sock_cliente;
}

// Recibe los bloques de 1024 bytes del socket y los guarda en disco
void recibir_fichero(int sock_cliente, const char *nombre_destino) {
    int fd;
    char buffer[TAM_BLOQUE];
    ssize_t bytes_recibidos;
    size_t total_bytes = 0;

    fd = open(nombre_destino, O_CREAT | O_WRONLY | O_TRUNC, 0666);
    if (fd < 0) {
        close(sock_cliente);
        error_fatal("Error al crear el fichero de destino");
    }

    while ((bytes_recibidos = read(sock_cliente, buffer, TAM_BLOQUE)) > 0) {
        if (write(fd, buffer, bytes_recibidos) < 0) {
            close(fd);
            close(sock_cliente);
            error_fatal("Error al escribir en el fichero local");
        }
        total_bytes += bytes_recibidos;
    }

    if (bytes_recibidos < 0) {
        perror("Error durante la lectura del socket");
    } else {
        printf("Recepcion completada: %zu bytes guardados en '%s'.\n", total_bytes, nombre_destino);
    }

    close(fd);
}

int main() {
    int sock_cliente;

    printf("Conectando al servidor %s:%d...\n", IP_SERVIDOR, PUERTO);
    sock_cliente = conectar_al_servidor(IP_SERVIDOR, PUERTO);

    recibir_fichero(sock_cliente, ARCHIVO_DESTINO);

    close(sock_cliente);
    return 0;
}