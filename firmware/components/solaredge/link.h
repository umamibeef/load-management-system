#pragma once
// The network connection to the inverter. Nothing here waits: step() does what it can at once and returns.
// Plain sockets, so that test/solaredge/test.sh can run it on a computer against a pretend inverter.
#ifdef ESP_PLATFORM
#include "lwip/sockets.h"
#else
#include <arpa/inet.h>
#include <netinet/in.h>
#include <sys/select.h>
#include <sys/socket.h>
#endif
#include <errno.h>
#include <fcntl.h>
#include <unistd.h>
#include "inverter.h"

namespace solaredge {
class Link {
 public:
  Inverter inverter;

  bool connected() const { return up_; }

  // ip 0 = no inverter. Call it often. It tries again 10 seconds after a failure
  void step(uint32_t now, uint32_t ip, int port) {
    if (ip != ip_ || port != port_) {
      close_(now);
      ip_ = ip;
      port_ = port;
      closed_at_ = now - AGAIN;
    }
    if (!ip) {
      return;
    }
    if (fd_ < 0) {
      if (now - closed_at_ >= AGAIN) {
        open_(now);
      }
      return;
    }
    if (!up_) {
      wait_(now);
      return;
    }
    uint8_t b[96];
    for (;;) {
      const int n = (int) ::recv(fd_, b, sizeof(b), 0);
      if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
        break;
      }
      if (n <= 0 || !inverter.hear(b, n)) {
        close_(now);
        return;
      }
    }
    const int n = inverter.stuck(now) ? -1 : inverter.ask(now, b);
    if (n < 0 || (n && ::send(fd_, b, (size_t) n, 0) != n)) {
      close_(now);
    }
  }

 protected:
  static constexpr uint32_t AGAIN = 10000, PATIENCE = 5000;

  void close_(uint32_t now) {
    if (fd_ >= 0) {
      ::close(fd_);
    }
    fd_ = -1;
    up_ = false;
    closed_at_ = now;
  }

  void open_(uint32_t now) {
    fd_ = ::socket(AF_INET, SOCK_STREAM, 0);
    if (fd_ < 0) {
      closed_at_ = now;
      return;
    }
    opened_at_ = now;
#ifdef SO_NOSIGPIPE
    const int one = 1;
    ::setsockopt(fd_, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one));
#endif
    struct sockaddr_in to = {};
    to.sin_family = AF_INET;
    to.sin_port = htons((uint16_t) port_);
    to.sin_addr.s_addr = htonl(ip_);
    if (::fcntl(fd_, F_SETFL, ::fcntl(fd_, F_GETFL, 0) | O_NONBLOCK) < 0 ||
        (::connect(fd_, (struct sockaddr *) &to, sizeof(to)) < 0 && errno != EINPROGRESS)) {
      close_(now);
    }
  }

  // Until the other side has answered
  void wait_(uint32_t now) {
    fd_set w;
    FD_ZERO(&w);
    FD_SET(fd_, &w);
    struct timeval none = {0, 0};
    const int r = ::select(fd_ + 1, nullptr, &w, nullptr, &none);
    int bad = 0;
    socklen_t size = sizeof(bad);
    if (r < 0 || (r == 0 && now - opened_at_ >= PATIENCE) ||
        (r > 0 && (::getsockopt(fd_, SOL_SOCKET, SO_ERROR, &bad, &size) < 0 || bad))) {
      close_(now);
    } else if (r > 0) {
      up_ = true;
      inverter.connected(now);
    }
  }

  int fd_ = -1, port_ = 0;
  uint32_t ip_ = 0, closed_at_ = 0, opened_at_ = 0;
  bool up_ = false;
};
}  // namespace solaredge
