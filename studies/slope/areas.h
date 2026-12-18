// Rectangular 8-connected expansions, with both orientations, centered.
namespace areas {
I val[5][65536], high[5][65536], paid;
int f(int x, int h, int w) {
  int c = 0;
  for (int t = 0; t < 2; t++) {
    for (int i = (4 - h) / 2; i <= (5 - h) / 2; i++)
      for (int j = (4 - w) / 2; j <= (5 - w) / 2; j++) {
        int mask = 0;
        for (int k = 0; k < h; k++)
          mask |= ((1 << w) - 1) << (4 * (i + k) + j);
        c += bool(mask & x);
      }
    swap(h, w);
  }
  return c * (4 >> ((h & 1) + (w & 1)));
}
void load(istream &in) {
  I fee[34];
  for (auto &v : fee) {
    in >> v;
    assert(in && v >= 0 && v < 1000000000000LL);
  }
  for (int i = 30; i < 34; i++)
    paid += 4 * fee[i];
  for (int x = 0; x < 65536; x++) {
    int a[5][5];
    for (int i = 1; i <= 4; i++)
      for (int j = 1; j <= 4; j++)
        a[i][j] = f(x, i, j);
    int p = 0;
    for (int d = 0; d < 5; d++) {
      I u = 0;
      for (int h = 1; h <= 3; h++)
        for (int w = h; w <= 3; w++)
          u += fee[p++] *
               (a[h + 1][w] + a[h][w + 1] - a[h][w] - a[h + 1][w + 1]);
      if (d > 0 && x) {
        int r = 2 * d + 3;
        u += fee[29 + d] * (4 + (r - 3) * (8 - a[3][4]));
      }
      val[d][x] = high[d][x] = u;
      for (int y = x; y; y &= y - 1)
        high[d][x] = max(high[d][x], high[d][x ^ (y & -y)]);
    }
  }
}
I bonus(int z, int r, int l, int p, int q) {
  return val[0][z] + val[1][r] + val[2][l] + val[3][p] + val[4][q] -
         ((z & 0x660) ? paid : 0);
}
I bound(int z) {
  return val[0][z] + high[1][z] + high[2][z] + high[3][z] + high[4][z] -
         ((z & 0x660) ? paid : 0);
}
I width(int z, int r, int l) {
  return val[0][z] + val[1][r] + val[2][l] + high[3][l] + high[4][l] -
         ((z & 0x660) ? paid : 0);
}
} // namespace areas
