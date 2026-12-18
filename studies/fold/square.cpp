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
  void emit() const {
    cout << w << " " << w << '\n';
    for (int r = 0; r < w; r++) {
      string s(w, '.');
      for (int c = 0; c < w; c++)
        if ((open[(r + 1) * stride + 1 + c / 64] >> (c % 64)) & 1)
          s[c] = '#';
      if (r == 0) {
        assert(s[w - 1] == '#');
        s[w - 1] = 'S';
      }
      cout << s << '\n';
    }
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
int R;
unique_ptr<Board> board;
struct Copies {
  int n;
  void point(int x, int y) {
    for (int s : {-1, 1}) {
      board->mark(R + 2 - s * y, R + s * x);
      board->mark(R + 2 + s * x, R - s * y);
    }
  }
  void mark(int u, int v) {
    if (u <= 2 || v <= 2 || u + v > 2 * n)
      return;
    assert((u - v) % 2 == 0);
    point((u - v) / 2, (u + v) / 2 - 2);
  }
} tri;
struct Tile {
  int A, B, D, T;
  vector<string> grid, updated;
  void read(istream &f) {
    f >> A >> B >> D >> T;
    assert(f);
    grid.resize(2 * A + 1);
    for (int i = 0; i <= 2 * A; i++) {
      f >> grid[i];
      assert(f && int(grid[i].size()) == B + 1 - i % 2);
    }
  }
  void patches(istream &f) {
    updated = grid;
    int u, v, k;
    while (f >> u >> v >> k) {
      assert(abs(u) < A && abs(v) < B && ((u ^ v) & 1) == 0);
      char &cell = updated[A + u][(B + v) / 2];
      cell = cell == '#' ? '.' : '#';
    }
  }
  int descend(int mask, int s) {
    return 2 | (((mask >> (4 + 2 * s)) & 3) << 2) | (48 * ((mask >> s) & 1)) |
           (192 * ((mask >> (2 + s)) & 1));
  }
  void visit(int a, int b, int u, int v, int su, int sv, int mask = 0) {
    if (u - a + v - b > tri.n * 2)
      return;
    if (a == A && b == B) {
      for (int i = 0; i <= 2 * A; i++) {
        int x = u + su * (i - a);
        if (x + v - b > 2 * tri.n)
          continue;
        int l = max(-b, sv == 1 ? -v + 1 : x + v - 2 * tri.n);
        int h = min(b, sv == 1 ? 2 * tri.n - x - v : v - 1);
        for (int j = l + ((l ^ i) & 1); j <= h; j += 2)
          if (((mask >> (i < 40 || i > 2 * A - 40
                             ? 2 * (i > A) + (j > 0)
                             : 4 + 2 * (j > 0) + (i > A))) &
                       1
                   ? updated
                   : grid)[i][(j + B) / 2] == '#' &&
              i != 0)
            tri.mark(x, v + sv * j);
      }
      return;
    }
    for (int i = -a + 2; i <= -2; i++)
      tri.mark(u + su * i, v - sv * (i & 1));
    for (int r : {-1, 1})
      for (int s : {-1, 1}) {
        if (s == 1) {
          for (int j = -b / 2 + 1; j <= -2; j++)
            tri.mark(u + su * (j & 1) * (-1), v + sv * r * (b / 2 + j));
        }
        int x = u + su * s * a / 2, y = v + sv * r * b / 2;
        // After two enlargements, each child has its start removed.
        if (a / 2 != A)
          tri.mark(x - su * s * (a / 2 - 1), y - sv * r);
        visit(a / 2, b / 2, x, y, su * s, sv * r,
              descend(descend(mask, r > 0), s > 0));
      }
  }
} tile;
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  if (argc < 2 || argc > 3) {
    cerr << "square <wires.txt> [--emit]\n";
    return 1;
  }
  ifstream f("seed.txt"), w(argv[1]), pat("patch.txt");
  assert(f && w && pat);
  tile.read(f);
  tile.patches(pat);
  int L, x, h, p;
  w >> L >> x >> h >> p;
  assert(w && L > 0 && L % 2 == 0 && L <= 100000 && 0 < h && h < 500);
  int n = tri.n = L / 2;
  R = n + h;
  board = make_unique<Board>(2 * R + 3);
  int a = tile.A;
  while (a < n)
    a *= 2;
  int b = tile.B * (a / tile.A);
  tile.visit(a, b, a, b, 1, 1);
  // Each interval is a horizontal run in the upper triangle, copied four ways.
  for (int j = 0; j < p; j++) {
    int y, l, r;
    w >> y >> l >> r;
    assert(w && 0 < l && l <= r && r < L && y >= 1 && y <= h);
    for (int i = l; i <= r; i++)
      tri.point(i - n, n + y - 2);
  }
  int e = x - n;
  tri.point(e, R - 1);
  for (int i = -R; i <= e; i++)
    tri.point(i, R);
  for (int i = R + 1; i <= R + 2; i++)
    board->mark(R + 2 - i, 0), board->mark(2 * R + 2, R + i);
  for (int i = -R; i <= R + 2; i++)
    board->mark(0, R + i), board->mark(R + 2 - i, 2 * R + 2);
  if (argc == 3) {
    assert(string(argv[2]) == "--emit");
    board->emit();
  } else
    board->simulate();
}
