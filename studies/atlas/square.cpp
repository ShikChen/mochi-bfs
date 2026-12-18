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
  void set(int r, int c, char ch) {
    assert(r >= 0 && r < w && c >= 0 && c < w && (ch == '#' || ch == '.'));
    Word &p = open[(r + 1) * stride + 1 + c / 64];
    Word mask = 1ULL << (c % 64);
    if (ch == '#')
      mark(r, c);
    else if (p & mask) {
      p ^= mask;
      --cells;
    }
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
const char *data0[8] = {
    "000bff800beffff7fffdd7dfffefef99aa9fbbdeaec5465fbbb7f8faaf8fdf7bba4d64bd7e"
    "fefebaebfffdfffd0417fdffff81f7c0fe007ff4005ffbff7febdebfbfffdf97bd3ef3f3de"
    "d555beffff7110111afffd74b5697bdfbdfd9b37fffffffbf7efffffff",
    "000bff800bdffff7fffdd7b7ffeedf91aa37efdfbedd57c6a7bdfde6b25ebf7d7e5d75fffe"
    "fbfe820bfffff7c0fbe07f003ffa002ffbffdff5ef5fd7ffaf4bde97f9f9fc6eaec77defbe"
    "8c18bd6ff6bf4aa5ffefdff9bdecffffffff7bdfffffff800000000000",
    "000bff800bef7ff7ff7bd7deffefeef7aa9dd3dead4d465bffb7f86aaf86af7bb54d64aefe"
    "feecbaebdf7dffdd0417bdffff81f7c07e007f7a005efdff7ef5debdd7ffdd49bd3b73f3d8"
    "7555b7ffff7698110d5ffd6e95695fdfbddf7b37bfffffbef7ef7fffff",
    "000bff800bdf7ff7ff7bd7b6ffeedef7aa35dbdfbd4557c34bbdf8dab256ef7d754d75efbe"
    "fbecba0bdffff7dd07e03df83f81f02f7e0fdf7a0f5efdffaee5de95eff9fd59aec3fbefb8"
    "cd18b7abf6b55aa5eeffdfeccdecdfffffddfbdfbfffff800000000000",
    "000bfe000bdcfff7fefdd7b5ffeedd99aa3bbbdb5ac542b7bbbf70faab0fdf75ea4d655d7e"
    "fddebae9bffdffbd04177dffff01f7c0fe007ef400bdfbfefdebdd7bbffebb97b256f3f3b6"
    "d5570effffe11032daffead4b54bbbdfbfbd9bdf7fffff7bf7befffffe",
    "000bfe000bdcfff7fefdd7b5ffeedd99aa3bbbdb5ac542b7bbbf70faab0fdf75ea4d655d7e"
    "fddebae9bffdffbd04177dffff01f7c0fe007efa00bdfbfffdf5dd7bcfffbab1b257fbf2b1"
    "9d5f0d4bdfeb4aa15feffdd9bdf7bfffffbf7bef7fffff000000000000",
    "000bfe000bdc7ff7fe7bd7b4ffeedcf7aa39d3db594d42b3ffbf706aab06af75e54d654efe"
    "fdccbae99f7dff9d04173dffff01f7c07e007e7a00bcfdfefcf5dd79d7feb949b25373f3b0"
    "755707ffffe69832cd5feace954b9fdfbf9f7bdf3fffff3ef7be7ffffe",
    "000bff000bde7ff7fe7bd7bcffeedcf7aa29dbdff94547834bb770daab66ef77654d69cfbe"
    "edccbad69ffdff9d042e3dffde01f7807e00fe7a00bcfdfefce5dd79effeb959b253fbfbf0"
    "cd5f07abdde55aa14effdfcccded9fffff9dfbdf3fffff000000000000"};
vector<pair<int, int>> core[8];
void init() {
  for (int m = 0; m < 8; ++m) {
    int z = 1;
    for (int u = -17; u <= 17; ++u)
      for (int v = -22 - (u & 1); v <= 23; v += 2) {
        char c = data0[m][z / 4];
        int y = c >= 'a' ? c - 'a' + 10 : c - '0';
        if (y & (8 >> (z % 4)))
          core[m].emplace_back(u, v);
        ++z;
      }
    assert(z == 824);
  }
}
// Only differences matter. Depths are equal for every state once k >= 2.
int height(int k, int m) {
  return k == 0   ? (m == 1 || m == 3 || m == 7 ? 41 : 43)
         : k == 1 ? (m == 6 ? 63 : 65)
                  : 99;
}
// Axes alternate direction at each fork. The entrance itself is omitted.
void visit(int k, int a, int b, int x, int y, int dx, int dy, int m, bool rev,
           bool turn) {
  if (x + y - a - b > 2 * tri.n)
    return;
  auto put = [&](int u, int v) {
    if (turn && u == -a + 1 && v == -1)
      v = 1;
    tri.mark(x + dx * (rev ? v : u), y + dy * (rev ? u : v));
  };
  if (k == 0) {
    for (auto [u, v] : core[m])
      put(u, v);
    return;
  }
  for (int i = -a + 1; i <= -2; ++i)
    put(i, -(i & 1));
  int l = 2 + ((m >> 1) & 1) + 4 * (m & 1), r = (m >> 2) + 4 * (m & 1);
  int diff = height(k - 1, l) - height(k - 1, r);
  if (diff)
    put(0, 0);
  for (int s : {-1, 1}) {
    int c = s < 0 ? l : r;
    if (rev)
      visit(k - 1, b / 2, a, x + dx * s * (b / 2), y, dx * s, dy, c, false,
            s * diff > 0);
    else
      visit(k - 1, b / 2, a, x, y + dy * s * (b / 2), dx, dy * s, c, true,
            s * diff > 0);
  }
}
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  if (argc < 3 || argc > 4) {
    cerr << "square <wires.txt> <band.txt or -> [--emit]\n";
    return 1;
  }
  ifstream w(argv[1]);
  init();
  int L, x, h, p;
  w >> L >> x >> h >> p;
  assert(w && L > 0 && L % 2 == 0 && L <= 100000 && 0 < h && h < 500);
  int n = tri.n = L / 2;
  R = n + h;
  board = make_unique<Board>(2 * R + 3);
  if (n <= 6144)
    visit(17, 6144, 9216, 6144, 9216, 1, 1, 7, false, false);
  else
    visit(18, 9216, 12288, 9216, 12288, 1, 1, 7, false, false);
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
  if (string(argv[2]) != "-") {
    int N = 2 * R + 3;
    ifstream band(argv[2]);
    assert(band);
    for (int i = 2; i < 47; i++) {
      string m;
      band >> m;
      assert(int(m.size()) == N - 168);
      for (int j = 84; j < N - 84; j++) {
        char c = m[j - 84];
        board->set(i, j, c);
        board->set(j + 2, i - 2, c);
        board->set(N + 1 - i, N - 3 - j, c);
        board->set(N - 1 - j, N - 1 - i, c);
      }
    }
  }
  if (argc == 4) {
    assert(string(argv[3]) == "--emit");
    board->emit();
  } else
    board->simulate();
}
