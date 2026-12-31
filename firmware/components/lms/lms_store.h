#pragma once
// Saves records in flash without ever erasing while a circuit is on. Erasing stops the program for up to 0.4 s,
// long enough for the watchdog to drop every output. Writing 256 bytes takes about a millisecond.
// The space is a ring. Records go one after another, and the newest one with a correct checksum counts.
#include "lms_util.h"

namespace ls {
// Erase: one sector of 4096
struct Flash {
  virtual bool read(uint32_t at, uint8_t *d, uint32_t n) = 0;
  virtual bool write(uint32_t at, const uint8_t *d, uint32_t n) = 0;
  virtual bool erase(uint32_t at) = 0;
};

constexpr uint32_t SECTOR = 4096;

template <int REC>
class Store {  // REC: record size, a power of two
 public:
  static constexpr int BODY = REC - 12;
  uint32_t seq = 0;
  int32_t last = -1;  // place of the newest record

  bool begin(Flash *f, uint32_t size) {
    f_ = f;
    count_ = (int32_t) (size / REC);
    seq = 0;
    last = -1;
    uint8_t h[8];
    for (int32_t i = 0; i < count_; i++) {
      if (f_->read((uint32_t) i * REC, h, 8) && (get32(h) & 0xffff) == MAGIC &&
          (last < 0 || (uint32_t) get32(h + 4) - seq < 0x80000000u) && read(i, rec_) >= 0) {
        seq = (uint32_t) get32(h + 4);
        last = i;
      }
    }
    next_ = last < 0 ? 0 : (last + 1) % count_;
    free_ = 0;
    // Steps over a write cut off by a power failure
    for (int32_t k = 0; k < (int32_t) (SECTOR / REC) && !blank_(next_); k++) {
      next_ = (next_ + 1) % count_;
    }
    while (free_ < count_ - 1 && blank_((next_ + free_) % count_)) {
      free_++;
    }
    return last >= 0;
  }

  // Length of the record at place i, body at raw + 8. -1 when it is damaged
  int read(int32_t i, uint8_t *raw) {
    if (!f_->read((uint32_t) i * REC, raw, REC) || (get32(raw) & 0xffff) != MAGIC) {
      return -1;
    }
    int n = raw[2] | raw[3] << 8;
    return n > BODY || crc(raw, 8 + BODY) != (uint32_t) get32(raw + REC - 4) ? -1 : n;
  }

  int load(uint8_t *d) {
    if (last < 0) {
      return -1;
    }
    int n = read(last, rec_);
    for (int i = 0; i < n; i++) {
      d[i] = rec_[8 + i];
    }
    return n;
  }

  int32_t free() const { return free_; }

  // False: no erased space, or the write failed. The old record still counts
  bool add(const uint8_t *d, int n) {
    if (n > BODY || free_ < 1) {
      return false;
    }
    for (auto &b : rec_) {
      b = 0;
    }
    put32(rec_, (int32_t) (MAGIC | (uint32_t) n << 16));
    put32(rec_ + 4, (int32_t) (seq + 1));
    for (int i = 0; i < n; i++) {
      rec_[8 + i] = d[i];
    }
    put32(rec_ + REC - 4, (int32_t) crc(rec_, 8 + BODY));
    int32_t at = next_;
    next_ = (next_ + 1) % count_;
    free_--;
    // The start goes last
    for (int o = REC - (REC > 256 ? 256 : REC); o >= 0; o -= 256) {
      if (!f_->write((uint32_t) at * REC + (uint32_t) o, rec_ + o, REC > 256 ? 256 : REC)) {
        return false;
      }
    }
    if (read(at, rec_) != n) {
      return false;
    }
    seq++;
    last = at;
    return true;
  }

  // Erases one sector. Only call this with every output off. False: nothing left to do
  bool make_room() {
    constexpr int32_t PER = SECTOR / REC;
    int32_t s = (next_ + free_ + PER - 1) / PER * PER % count_;
    if (free_ + 2 * PER >= count_ || (last >= 0 && last / PER == s / PER)) {
      return false;
    }
    if (!f_->erase((uint32_t) s * REC)) {
      return false;
    }
    free_ = ((s - next_ + count_) % count_) + PER;
    return true;
  }

  static uint32_t crc(const uint8_t *d, int n) {
    uint32_t c = ~0u;
    for (int i = 0; i < n; i++) {
      c ^= d[i];
      for (int k = 0; k < 8; k++) {
        c = c >> 1 ^ (0xEDB88320u & (0u - (c & 1)));
      }
    }
    return ~c;
  }

 protected:
  static constexpr uint32_t MAGIC = 0x534C;

  bool blank_(int32_t i) {
    if (!f_->read((uint32_t) i * REC, rec_, REC)) {
      return false;
    }
    for (uint8_t b : rec_) {
      if (b != 0xff) {
        return false;
      }
    }
    return true;
  }

  Flash *f_ = nullptr;
  int32_t count_ = 0, next_ = 0, free_ = 0;
  uint8_t rec_[REC];
};
}  // namespace ls
