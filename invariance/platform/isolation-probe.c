#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <sys/socket.h>
#include <unistd.h>
int main(void) {
    int fd = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0);
    struct sockaddr_in local = {.sin_family = AF_INET, .sin_port = 0};
    inet_pton(AF_INET, "127.0.0.1", &local.sin_addr);
    if (fd < 0 || bind(fd, (struct sockaddr *)&local, sizeof(local))) return 1;
    close(fd);
    fd = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0);
    struct sockaddr_in external = {.sin_family = AF_INET, .sin_port = htons(443)};
    inet_pton(AF_INET, "192.0.2.1", &external.sin_addr);
    if (fd < 0 || connect(fd, (struct sockaddr *)&external, sizeof(external)) == 0 ||
        (errno != ENETUNREACH && errno != EHOSTUNREACH)) return 2;
    close(fd);
    fd = open("/isolation-test-write", O_WRONLY | O_CREAT, 0600);
    if (fd >= 0 || errno != EROFS || getuid() == 0) return 3;
    puts("non-root uid, loopback available, simulated egress unreachable, root filesystem read-only");
    return 0;
}
