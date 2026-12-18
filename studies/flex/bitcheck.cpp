#ifdef NDEBUG
#error Build with assertions enabled
#endif
#include <bits/stdc++.h>
using namespace std;
using Word = uint64_t;
// One bit per square. Two empty words and two empty rows prevent wraparound.
class Board {
  int w, stride, words, start = -1;
  vector<Word> open;
  long long cells = 0;

public:
  explicit Board(int side)
      : w(side), stride((w + 63) / 64 + 2), words((w + 2) * stride),
        open(words) {}
  void mark(int r, int c) {
    assert(0 <= r && r < w && 0 <= c && c < w);
    Word &p = open[(r + 1) * stride + 1 + c / 64];
    Word mask = 1ULL << (c % 64);
    if (!(p & mask))
      cells++;
    p |= mask;
  }
  void simulate() {
    // Entire board from one source, ignoring all time stamps and symmetries.
    vector<Word> cur(words), nxt(words);
    start = stride + 1 + (w - 1) / 64;
    cur[start] = 1ULL << ((w - 1) % 64);
    assert(open[start] & cur[start]);
    open[start] ^= cur[start];
    vector<int> active{start}, next;
    bool dense = false;
    long long reached = 0, ct = 1, peak = 0, last = 0;
    int peakRound = 0, round = 0;
    while (ct) {
      ++round;
      reached += ct;
      last = ct;
      if (ct > peak)
        peak = ct, peakRound = round;
      ct = 0;
      if (!dense) {
        // Each nonempty word is scheduled at most once per layer.
        auto take = [&](int i, Word v) {
          v &= open[i];
          if (!v)
            return;
          open[i] ^= v;
          if (!nxt[i])
            next.push_back(i);
          nxt[i] |= v;
          ct += __builtin_popcountll(v);
        };
        for (int i : active) {
          Word v = cur[i];
          cur[i] = 0;
          take(i, (v << 1) | (v >> 1));
          take(i - 1, v << 63);
          take(i + 1, v >> 63);
          take(i - stride, v);
          take(i + stride, v);
        }
        swap(active, next);
        next.clear();
        if (active.size() > size_t(words / 14))
          dense = true;
      } else {
        // For wide wavefronts, compute every destination word in order.
        for (int i = stride; i < words - stride; i++) {
          Word x = cur[i];
          Word v = ((x << 1) | (x >> 1) | (cur[i - 1] >> 63) |
                    (cur[i + 1] << 63) | cur[i - stride] | cur[i + stride]) &
                   open[i];
          open[i] ^= v;
          nxt[i] = v;
          ct += __builtin_popcountll(v);
        }
      }
      swap(cur, nxt);
    }
    long long area = 1LL * w * w;
    cout << "side " << w << " area " << area << " reachable " << reached
         << " stranded " << cells - reached << '\n'
         << "T " << peak << " round " << peakRound << " last " << last
         << " rounds " << round << " 5T-area " << 5 * peak - area << " ratio "
         << setprecision(15) << peak * 1. / area << '\n';
  }
};

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int h, w;
  cin >> h >> w;
  assert(h == w && w > 0 && h * w >= 1000000 && h * w <= 32000000);
  Board b(w);
  string s;
  for (int i = 0; i < h; i++) {
    cin >> s;
    assert(int(s.size()) == w);
    for (int j = 0; j < w; j++) {
      assert(s[j] == '#' || s[j] == '.' || s[j] == 'S');
      assert((s[j] == 'S') == (i == 0 && j == w - 1));
      if (s[j] != '.')
        b.mark(i, j);
    }
  }
  assert(!(cin >> s));
  b.simulate();
}
