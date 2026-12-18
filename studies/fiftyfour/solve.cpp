#include <bits/stdc++.h>
using namespace std;
using U = uint64_t;
int H = 8, W = 12, root = 4, top = 9;
struct F {
  int s, up, down;
};
// Positive labels differ by one on a useful transit face. For a terminal
// face all positive labels are 1. Zero is a missing node.
inline F face(int a, int b, int c, int d, int row, int col) {
  if (row == 0 && col <= root + 1)
    return {};
  int t = max(max(a, b), max(c, d));
  if (!t)
    return {};
  if (t == 1)
    return {1, 0, a + b + c + d == 1 ? 1 : 0};
  int m = min(min(a ? a : 15, b ? b : 15), min(c ? c : 15, d ? d : 15));
  if (t - m != 1)
    return {};
  return {0, m, ((a == t) + (b == t) + (c == t) + (d == t) == 1) ? t : 0};
}
int st(int v, F f) {
  return v ? ((v % 16 == f.up ? 16 : 0) | (v % 16 == f.down ? 32 : 0)) : 0;
}
// value t and bits if up/down provided
inline bool one(int a, int b, bool up) {
  if (up)
    return !b || b == a || b == a + 1;
  return !b || (a > 1 && b == a - 1);
}
// The two remaining faces have a fixed neighbour each.
bool poss(int v, int b, int c) {
  if (!v)
    return true;
  if (v >= 48)
    return true;
  int a = v & 15;
  if (v & 32)
    return one(a, b, 1) || one(a, c, 1);
  if (v & 16)
    return one(a, b, 0) || one(a, c, 0);
  return (one(a, b, 1) && one(a, c, 0)) || (one(a, b, 0) && one(a, c, 1));
}
inline int at(U x, int i) { return x >> (i * 6) & 63; }
inline U put(U x, int i, int v) { return x ^ (U(at(x, i) ^ v) << (i * 6)); }
const U MASK = (1ULL << 54) - 1;
struct Table {
  vector<U> t;
  size_t n = 0;
  static U hashkey(U x) {
    x ^= x >> 30;
    x *= 0xbf58476d1ce4e5b9ULL;
    x ^= x >> 27;
    x *= 0x94d049bb133111ebULL;
    return x ^ (x >> 31);
  }
  void reset(size_t sz = 1 << 16) {
    t.assign(sz, 0);
    n = 0;
  }
  void add(U u, int v) {
    size_t mask = t.size() - 1;
    U z = u | (U(v + 1) << 54);
    size_t i = hashkey(u) & mask;
    for (; t[i]; i = (i + 1) & mask)
      if ((t[i] & MASK) == u) {
        t[i] = max(t[i], z);
        return;
      }
    t[i] = z;
    if (++n * 10 >= 7 * t.size()) {
      if (t.size() >= (1 << 25)) {
        cerr << "size abort\n";
        exit(3);
      }
      vector<U> tmp;
      tmp.swap(t);
      reset(tmp.size() * 2);
      for (U x : tmp)
        if (x)
          add(x & MASK, (x >> 54) - 1);
    }
  }
};

int ok[64][16][16];
int viable[64][64][16][16]; // old and next old, new and second next old
// For each possible new label, forget A, then check B can finish in one face.
void prep() {
  for (int a = 0; a < 64; a++)
    for (int b = 0; b <= top; b++)
      for (int c = 0; c <= top; c++)
        ok[a][b][c] = poss(a, b, c);
  for (int a = 0; a < 64; a++)
    for (int b = 0; b < 64; b++)
      for (int c = 0; c <= top; c++)
        for (int k = 0; k <= top; k++) {
          if ((a & 15) > top || (b & 15) > top)
            continue;
          for (int d = 0; d <= top; d++) {
            F f = face(a & 15, b & 15, c, d, 1, 0);
            int va = a | st(a, f), vb = b | st(b, f);
            if (va && va < 48)
              continue;
            if (vb && vb < 48) {
              if (vb < 16 || !one(vb & 15, d, vb >= 32) ||
                  !one(vb & 15, k, vb >= 32))
                continue;
            }
            viable[a][b][c][k] |= 1 << d;
          }
        }
}

inline bool reach(U u, int r) {
  // A node without up must reach a marked node on this frontier.
  // Take the upper envelope of label minus row distance.
  // With two vertices in one row, equal labels alone do not suffice.
  U m = u;
  int best[8] = {};
  int ex = at(m, H);
  for (int i = 0; i < H; ++i) {
    int v = at(m, i);
    if (v & 16)
      best[i] = v & 15;
  }
  if (ex & 16)
    best[r] = max(best[r], ex & 15);
  for (int i = 1; i < H; i++)
    best[i] = max(best[i], best[i - 1] - 1);
  for (int i = H - 2; i >= 0; i--)
    best[i] = max(best[i], best[i + 1] - 1);
  for (int i = 0; i < H; i++) {
    int v = at(m, i);
    if (v && !(v & 16)) {
      int q = best[i];
      if (q < (v & 15))
        return false;
      if (i == r && (ex & 16) && (ex & 15) == (v & 15) &&
          (i == 0 || best[i - 1] <= q) && (i == H - 1 || best[i + 1] <= q))
        return false;
    }
  }
  if (ex && !(ex & 16)) {
    int q = best[r], v = at(m, r);
    if (q < (ex & 15))
      return false;
    if ((v & 16) && (v & 15) == (ex & 15) && (r == 0 || best[r - 1] <= q) &&
        (r == H - 1 || best[r + 1] <= q))
      return false;
  }
  return true;
}
// saved[k] contains the frontier scores before column k. The labels to
// insert are known from the following frontier, even though the flags differ.
vector<vector<U>> saved;
int label[8][12];
void backtrack(int score, bool rev) {
  U desired = U(score + 1) << 54;
  for (int k = W; k >= 0; --k) {
    int j = rev ? W - 1 - k : k;
    if (k < W)
      for (int r = 0; r < H; r++)
        label[r][j] = at(desired, r) & 15;
    bool found = false;
    for (U z : saved[k]) {
      U x = z & MASK;
      int val = (z >> 54) - 1;
      for (int i = 0; i <= H; ++i) {
        int a = at(x, H), b = i == H ? 0 : at(x, i),
            c = i == 0 ? 0 : at(x, i - 1);
        int d = k == W || i == H ? 0 : label[i][j];
        F f = face(a & 15, b & 15, c & 15, d, i, j + rev);
        if (a && (a | st(a, f)) < 48) {
          val = -1;
          break;
        }
        val += f.s;
        x = put(x, H, b | st(b, f));
        if (i)
          x = put(x, i - 1, c | st(c, f));
        if (i < H)
          x = put(x, i, d | st(d, f) | (d == top ? 16 : 0));
      }
      if (val >= 0 && (x | (U(val + 1) << 54)) == desired) {
        found = true;
        desired = z;
        break;
      }
    }
    if (!found)
      throw runtime_error("no predecessor");
  }
  if (desired != (1ULL << 54))
    throw runtime_error("wrong initial state");
  for (int i = 0; i < H; i++) {
    for (int j = 0; j < W; j++)
      cout << "0123456789abcdef"[label[i][j]];
    cout << '\n';
  }
}

// Run: ./solve root_index T reverse [height width prune]
int main(int argc, char **argv) {
  if (argc > 1)
    root = atoi(argv[1]);
  if (argc > 2)
    top = atoi(argv[2]);
  bool rev = argc > 3 ? atoi(argv[3]) : false;
  if (argc > 4)
    H = atoi(argv[4]);
  if (argc > 5)
    W = atoi(argv[5]);
  bool wide = argc > 7 && atoi(argv[7]);
  bool prune = argc <= 6 || atoi(argv[6]);
  if (H < 1 || H > 8 || W < 2 || W > 12 || root < 0 || root >= W - 1 ||
      top < 1 || top > 15)
    return 2;
  prep();
  Table A, B;
  A.reset();
  B.reset();
  A.add(0, 0);
  for (int jj = 0; jj <= W; jj++)
    for (int i = 0; i <= H; i++) {
      int j = rev ? W - jj - 1 : jj;
      if (i == 0) {
        saved.emplace_back();
        saved.back().reserve(A.n);
        for (U x : A.t)
          if (x)
            saved.back().push_back(x);
      }
      B.reset(max(1 << 9, int(A.t.size()) / 2));
      int high = 0;
      int mx = (i == H || jj == W) ? 0 : top - max(abs(root - j), i);
      mx = max(0, mx);
      if (i == 0 && (wide ? j == root || j == root - 1 : j <= root + 1))
        mx = j == root ? top : 0;
      int mn = i == 0 && j == root ? top : 0;
      // Around this face: a c    (a is about to leave the frontier)
      //                   b d    (d enters; slot H will store b)
      for (U packed : A.t)
        if (packed) {
          int v = (packed >> 54) - 1;
          U x = packed & MASK;
          int a = at(x, H), b = i == H ? 0 : at(x, i),
              c = i == 0 ? 0 : at(x, i - 1);
          int e = i >= H - 1 ? 0 : (at(x, i + 1) & 15);
          int mask = ((1 << (mx + 1)) - (1 << mn));
          if (prune && i > 0)
            mask &= viable[a][b][c & 15][e];
          while (mask) {
            int d = __builtin_ctz(mask);
            mask &= mask - 1;
            F f = face(a & 15, b & 15, c & 15, d, i, j + rev);
            if (a && (a | st(a, f)) < 48)
              continue;
            int vb = b | st(b, f), vc = c | st(c, f),
                vd = d | st(d, f) | (d == top ? 16 : 0);
            if (prune && i && !ok[vc][i < 2 ? 0 : at(x, i - 2) & 15][d])
              continue;
            if (prune && i < H) {
              int e2 = (i >= H - 2 ? 0 : (at(x, i + 2) & 15));
              int nx = i == H - 1 ? 0 : max(0, top - max(abs(root - j), i + 1));
              if (jj == W)
                nx = 0;
              if (!(viable[vb][(i == H - 1 ? 0 : at(x, i + 1))][d][e2] &
                    ((1 << (nx + 1)) - 1)))
                continue;
            }
            U u = put(x, H, vb);
            if (i)
              u = put(u, i - 1, vc);
            if (i < H)
              u = put(u, i, vd);
            if (prune && (rev ? j <= root : j >= root) &&
                !reach(u, min(i, H - 1)))
              continue;
            B.add(u, v + f.s);
            high = max(high, v + f.s);
          }
        }
      cerr << j << " " << i << " " << B.n << " " << high << " "
           << clock() * .000001 << endl;
      swap(A, B);
    }
  if (!A.n)
    cout << "0\n";
  else {
    if (A.n != 1 || (A.t[0] & MASK))
      throw runtime_error("bad terminal state");
    int score = (A.t[0] >> 54) - 1;
    cout << score << endl;
    backtrack(score, rev);
  }
}
