#include <bits/stdc++.h>
using namespace std;
using U = uint64_t;
int H = 9, W = 13, root = 3, top = 2;
struct F {
  int s, up, down;
};
inline F face(int a, int b, int c, int d, int row, int col) {
  if (!row || row == H || !col || col == W || (row == 1 && col <= root))
    return {};
  int t = max(max(a, b), max(c, d));
  if (!t)
    return {};
  if (t == 1)
    return {1, 0, a + b + c + d == 1 ? 1 : 0};
  int m = min(min(a ? a : 15, b ? b : 15), min(c ? c : 15, d ? d : 15));
  if (t == top && m == top && (a + b + c + d > top))
    return {0, top, 0};
  if (t - m != 1)
    return {};
  return {0, m, ((a == t) + (b == t) + (c == t) + (d == t) == 1) ? t : 0};
}
int st(int v, F f) {
  if (f.up == top && (v & 15) == top && (v & 16))
    return 32;
  return v ? ((v % 16 == f.up ? 16 : 0) | (v % 16 == f.down ? 32 : 0)) : 0;
}
// value t and bits if up/down provided
inline bool one(int a, int b, bool up) {
  if (up)
    return !b || b == a || b == a + 1;
  return !b || (a > 1 && b == a - 1) || (a == top && b == top);
}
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
const U MASK = (1ULL << 56) - 1;
// First two canonical component labels are at most 2,3.
U encode(U x) {
  assert(!(x & 0x30c));
  return (x & 3) | ((x & 0xf0) >> 2) | ((x >> 10) << 6);
}
U decode(U x) { return (x & 3) | ((x & 0x3c) << 2) | ((x >> 6) << 10); }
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
    assert(sz && !(sz & (sz - 1)));
    t.assign(sz, 0);
    n = 0;
  }
  void add(U u, int v) {
    size_t mask = t.size() - 1;
    U z = u | (U(v + 1) << 56);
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
          add(x & MASK, (x >> 56) - 1);
    }
  }
};

int ok[64][16][16];
int viable[64][64][16][16]; // old and next old, new and second next old
void prep() {
  for (int a = 0; a < 64; a++)
    for (int b = 0; b <= 10; b++)
      for (int c = 0; c <= 10; c++)
        ok[a][b][c] = poss(a, b, c);
  for (int a = 0; a < 64; a++)
    for (int b = 0; b < 64; b++)
      for (int c = 0; c <= 10; c++)
        for (int k = 0; k <= 10; k++) {
          if ((a & 15) > 10 || (b & 15) > 10)
            continue;
          for (int d = 0; d <= top; d++) {
            F f = face(a & 15, b & 15, c, d, 2, 2);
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

constexpr int rev = 0;
// The choice of entrance only affects columns through root+1.
// Advance one complete column, including both fictitious exterior rows.
Table advance_col(Table A, int jj, int pos) {
  root = pos;
  Table B;
  for (int i = 0; i <= H; i++) {
    int j = rev ? W - jj - 1 : jj;
    B.reset(max(1 << 16, int(A.t.size()) / 2));
    int high = 0;
    int mx = (i == H || jj == W) ? 0 : top;
    mx = max(0, mx);
    if (i == 0 && j <= root + 1)
      mx = j == root ? top : 0;
    int mn = i == 0 && j == root ? top : 0;
    // viabilities for the current set of adjacent free faces
    for (U packed : A.t)
      if (packed) {
        int v = (packed >> 56) - 1;
        U x = decode(packed & MASK);

        int comps[10] = {}, present = 0;
        for (int q = 0; q <= H; q++) {
          int m = at(x, q) & 15;
          if (m >= top) {
            comps[q] = m;
            present |= 1 << m;
            x = put(x, q, (at(x, q) & 48) | top);
          }
        }
        int a = at(x, H), b = i == H ? 0 : at(x, i),
            c = i == 0 ? 0 : at(x, i - 1);
        int e = i >= H - 1 ? 0 : (at(x, i + 1) & 15);
        int mask = ((1 << (mx + 1)) - (1 << mn));
        if ((rev ? j < root : j > root) && !present)
          mask &= ~(1 << top);
        if (i > 0)
          mask &= viable[a][b][c & 15][e];
        while (mask) {
          int d = __builtin_ctz(mask);
          mask &= mask - 1;
          F f = face(a & 15, b & 15, c & 15, d, i, j + rev);
          if (i == 1 && j + rev == root + 1 && !f.up)
            continue;
          if (a && (a | st(a, f)) < 48)
            continue;
          int vb = b | st(b, f), vc = c | st(c, f),
              vd = d | st(d, f) | (d == top && i == 0 && j == root ? 16 : 0);
          if (i && !ok[vc][i < 2 ? 0 : at(x, i - 2) & 15][d])
            continue;
          if (i < H) {
            int e2 = (i >= H - 2 ? 0 : (at(x, i + 2) & 15));
            int nx = i == H - 1 ? 0 : top;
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
          int A = comps[H], D = d == top ? 15 : 0, C = i ? comps[i - 1] : 0,
              L = i < H ? comps[i] : 0;
          int unionbits = f.up == top
                              ? ((1 << A) | (1 << D) | (1 << C) | (1 << L)) & ~1
                              : 0;
          int seen = 0, next = top, mp[16] = {};
          for (int q = 0; q <= H; q++) {
            int cc = q == H ? L : q == i ? D : comps[q];
            if (!cc)
              continue;
            if (unionbits & (1 << cc)) {
              seen |= unionbits;
              cc = 15;
            } else
              seen |= 1 << cc;
            if (!mp[cc])
              mp[cc] = next++;
            u = put(u, q, (at(u, q) & 48) | mp[cc]);
          }
          if (A && !(seen & (1 << A)) && (seen || (rev ? j > root : j < root)))
            continue;
          B.add(encode(u), v + f.s);
          high = max(high, v + f.s);
        }
      }
    cerr << j << " " << pos << " " << i << " " << B.n << " " << high << endl;
    swap(A, B);
  }
  return A;
}
int main() {
  prep();
  Table pre, gate, open;
  pre.reset();
  pre.add(0, 0);
  gate.reset();
  open.reset();
  for (int j = 0; j <= W; j++) {
    // After the first two entrance columns, all remaining conditions
    // are identical, so keep the larger score per equal state.
    if (open.n)
      open = advance_col(move(open), j, 3);
    if (gate.n) {
      Table released = advance_col(move(gate), j, j - 1);
      for (U z : released.t)
        if (z)
          open.add(z & MASK, int(z >> 56) - 1);
      gate.reset();
    }
    if (3 <= j && j <= 8)
      gate = advance_col(pre, j, j);
    if (j < 8)
      pre = advance_col(move(pre), j, 8);
  }
  if (open.n != 1 || (open.t[0] & MASK))
    throw runtime_error("bad terminal state");
  cout << int(open.t[0] >> 56) - 1 << endl;
}
