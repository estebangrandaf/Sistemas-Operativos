#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <sys/types.h>

#define PUERTO 9999
#define TAM_BLOQUE 1024
#define ARCHIVO_ORIGEN "Google.html"

// Funcion auxiliar para centralizar el manejo de errores
void error_fatal(const char *mensaje) {
    perror(mensaje);
    exit(EXIT_FAILURE);
}

// Crea, configura y pone a la escucha el socket del servidor
int inicializar_servidor(int puerto) {
    int sock_servidor;
    struct sockaddr_in dir_servidor;
    int opt = 1;

    sock_servidor = socket(AF_INET, SOCK_STREAM, 0);
    if (sock_servidor < 0) {
        error_fatal("Error al crear el socket del servidor");
    }

    // Permite reutilizar el puerto inmediatamente si se reinicia el servidor
    setsockopt(sock_servidor, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));

    memset(&dir_servidor, 0, sizeof(dir_servidor));
    dir_servidor.sin_family = AF_INET;
    dir_servidor.sin_addr.s_addr = INADDR_ANY;
    dir_servidor.sin_port = htons(puerto);

    if (bind(sock_servidor, (struct sockaddr *)&dir_servidor, sizeof(dir_servidor)) < 0) {
        close(sock_servidor);
        error_fatal("Error en bind()");
    }

    if (listen(sock_servidor, 5) < 0) {
        close(sock_servidor);
        error_fatal("Error en listen()");
    }

    return sock_servidor;
}

// Abre el fichero local y lo envia al cliente en bloques de 1024 bytes
void enviar_fichero(int sock_cliente, const char *nombre_fichero) {
    int fd;
    char buffer[TAM_BLOQUE];
    ssize_t bytes_leidos;

    fd = open(nombre_fichero, O_RDONLY);
    if (fd < 0) {
        perror("Error al abrir el fichero Google.html");
        return;
    }

    while ((bytes_leidos = read(fd, buffer, TAM_BLOQUE)) > 0) {
        if (write(sock_cliente, buffer, bytes_leidos) < 0) {
            perror("Error al enviar bloque por el socket");
            break;
        }
    }

    close(fd);
    printf("[Hijo %d] Fichero '%s' enviado correctamente.\n", getpid(), nombre_fichero);
}

// Gestiona la conexion dentro del proceso hijo creado con fork()
void atender_cliente(int sock_cliente, int sock_servidor) {
    close(sock_servidor); // El hijo no necesita el socket de escucha
    enviar_fichero(sock_cliente, ARCHIVO_ORIGEN);
    close(sock_cliente);
    exit(EXIT_SUCCESS);
}

int main() {
    int sock_servidor, sock_cliente;
    struct sockaddr_in dir_cliente;
    socklen_t tam_cliente = sizeof(dir_cliente);
    pid_t pid;

    sock_servidor = inicializar_servidor(PUERTO);
    printf("Servidor escuchando permanentemente en el puerto %d...\n", PUERTO);

    while (1) {
        sock_cliente = accept(sock_servidor, (struct sockaddr *)&dir_cliente, &tam_cliente);
        if (sock_cliente < 0) {
            perror("Error en accept()");
            continue;
        }

        printf("Cliente conectado desde %s\n", inet_ntoa(dir_cliente.sin_addr));

        pid = fork();
        if (pid < 0) {
            perror("Error en fork()");
            close(sock_cliente);
        } else if (pid == 0) {
            atender_cliente(sock_cliente, sock_servidor);
        } else {
            close(sock_cliente); // El padre cierra el descriptor del cliente y sigue escuchando
        }
    }

    close(sock_servidor);
    return 0;
}