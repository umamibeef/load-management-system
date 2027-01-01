#pragma once
// The display (4 lines of 20) and the four buttons beside its lines.
#include "lms_box.h"
#include "lms_glyph.h"

namespace ls {
class Ui {
 public:
  Screen scr;
  bool light = true;

  explicit Ui(Box &b) : b_(b) { scr.clear(); }

  void tick(uint32_t now, const bool down[BTNS]);  // every millisecond, before Box::tick
  void draw();                                     // about ten times a second

  bool home() const { return depth_ == 0; }

  const char *version = "0.1.0";
  bool forget_all = false;  // forget_all: factory reset confirmed
 protected:
  friend struct Probe;  // the tests and the simulator look at where the menu is

  enum Page : uint8_t {
    P_HOME,
    P_MENU,
    P_LIVE,
    P_LIVE_C,
    P_LIVE_BOX,
    P_FAULTS,
    P_FAULT,
    P_LOG,
    P_CIRCUITS,
    P_CIRCUIT,
    P_CAL,
    P_SETTINGS,
    P_GROUP,
    P_SETUP,
    P_CHECK_PICK,
    P_CHECK,
    P_NUM,
    P_TEXT,
    P_ASK,
    P_NOTE,
    P_TOTAL,
    P_HELP
  };

  enum Act : uint8_t { A_NONE, A_CHECK, A_TEST, A_RESTART, A_FACTORY, A_CLEAR, A_ZERO, A_FORGET, A_CAL, A_COUNT };

  struct Level {
    Page p;
    uint16_t a, top;
  };

  void go(Page p, uint16_t a = 0) {
    if (depth_ < 7) {
      st_[++depth_] = {p, a, 0};
    }
  }

  void back();
  void press(int k, bool held);
  void hold(int k);
  int items() const;
  Txt item(int i, bool &open) const;
  void pick(int i);
  void edit(bool circuit, int ch, int key);
  void text(uint8_t what, int ch, const char *s, int max, bool digits);
  void ask(Act a, const char *q1, const char *q2 = "", const char *q3 = "");

  static void fit(char *d, const char *s, int max) {
    Screen::lose(len(s) > max);
    copy(d, s, max);
  }

  void note(const char *t1, const char *t2 = "") {
    fit(q_[0], t1, 20);
    fit(q_[1], t2, 20);
    go(P_NOTE);
  }

  void act();
  // The steps of tick(), in order
  int read_buttons_(const bool d[BTNS]);
  void both_buttons_(int n);
  void act_on_buttons_();
  void let_go_(int i);
  void offer_count_();
  void watch_calm_(bool any);
  // A press on each kind of page
  const Def &editing_() const;
  void press_list_(int k, bool held);
  void turn_page_(int k, bool leave, int n, int step = 1);
  void press_check_(int k);
  void press_number_(int k);
  void press_text_(int k, bool held);
  void pick_circuit_(int c, int i);
  void pick_calibrate_(int i);
  void pick_setting_(int k);
  void pick_setup_(int i);
  void finish_text();
  void home_();
  void home_new_();
  void home_total_(int view);
  Txt box_line_() const;
  void splash_page_();
  void draw_list_();
  void draw_total_();
  void draw_circuit_();
  void draw_box_();
  void draw_fault_();
  void draw_log_();
  void draw_help_();
  void draw_check_();
  void draw_number_();
  void draw_text_();

  void more_() {  // the bottom line of a page with more pages
    scr.put(3, 0, tr("hold: back"));
    scr.right(3, tr("More"));
  }

  const char *state_word_(Why w) const;
  // What home shows now: 0 the circuits, 1 the big total, 2 the graph
  int view_() const;
  void one_();
  void graph_(int k, const char *name);
  void wide_bar_(int row, int32_t v, int32_t full);  // a bar and percent, the whole line
  void line_(int row, int c);
  // With more than four circuits, home has pages of three, and the bottom button goes to the next one. Left alone, the
  // pages turn by themselves, or stay on those with a fault. The first press then only stops that
  bool paged_() const { return b_.circuits() > 4; }
  int pages_() const { return (b_.circuits() + 2) / 3; }
  bool turning_() const;
  int page_now_() const;
  int circuit_at_(int button) const;  // -1: none
  char icon_(int c) const;  // the symbol for what circuit c is doing
  void bar_(int row, int x, int cells, int32_t v, int32_t full);
  void big_(int row, int x, const Txt &t);  // digits two lines high
  void record_();
  // Watts of all circuits, and what their breakers allow
  int32_t total_() const;
  bool whole_() const;
  int32_t limit_() const;
  int active(int i, int &f, int &c) const;
  bool list_page() const;
  Box &b_;
  Level st_[8] = {{P_HOME, 0, 0}};
  int depth_ = 0, page_ = 0;
  uint32_t now_ = 0, since_[BTNS] = {}, down_at_[BTNS] = {}, last_ = 0, both_ = 0, rep_ = 0, msg_at_ = 0;
  bool raw_[BTNS] = {}, down_[BTNS] = {}, dead_[BTNS] = {true, true, true, true}, done_[BTNS] = {}, chord_ = false,
       dark_press_ = false, unlocked_ = false;
  // What a number page and a text page are for
  static constexpr int NUM_CAL_V = 100, NUM_CAL_A = 101;  // above every setting

  enum : uint8_t { TX_NAME, TX_CODE_ENTER, TX_CODE_SET };

  bool ed_circ_ = false;
  int ed_ch_ = 0, ed_key_ = 0;
  int32_t val_ = 0;
  uint8_t tx_what_ = 0;
  int tx_ch_ = 0, tx_max_ = 20, pos_ = 0;
  bool digits_ = false;
  char buf_[NAME + 1] = {0};
  static constexpr int PAST = 20, PAST_S = 180;  // the graph: 20 columns of 3 minutes
  // Tens of watts. The last row: all circuits
  int16_t past_[CH + 1][PAST] = {};
  int32_t sum_[CH + 1] = {};
  int taken_ = 0;
  bool calm_ = false;
  uint32_t calm_at_ = 0;
  uint32_t took_at_ = 0;
  bool splash_ = true;
  Act act_ = A_NONE;
  int act_ch_ = 0;
  char q_[3][21] = {};
  int32_t cal_v_ = 0, cal_a_ = 0;
  char msg_[21] = {};
};
}  // namespace ls
