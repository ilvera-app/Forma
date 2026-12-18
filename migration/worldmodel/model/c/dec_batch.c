// C runtime of the proposer (model 2).  Same math as model2.py, no framework.  Greedy decoding, one move per step.
// build: gcc -O3 -march=native -DD=64 -DH=4 -DDH=16 -DFF=192 -DNE=2 -DND=2 dec.c -o dec -lm
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <stdint.h>
#include <immintrin.h>
#ifndef NV
#define NV 64
#endif
#ifndef NMV
#define NMV 31
#endif
#define MAXORD 40
#define TMAXC 192
#define SMAXC 96
typedef float f32;
static int NM_, LITID_;
static f32 *W; static size_t wpos;
static f32 *take(size_t n) { f32 *r = W + wpos; wpos += n; return r; }
typedef struct { f32 *wq, *wk, *wv, *wo; } Attn;
typedef struct { f32 *w1, *b1, *w2, *b2; } Ffn;
typedef struct { f32 *g, *b; } Ln;
typedef struct { Attn a; Ffn f; Ln l1, l2; } EncL;
typedef struct { Attn sa, ca; Ffn f; Ln l1, l2, l3; } DecL;
static f32 *emb; static EncL enc[NE]; static Ln enc_ln; static DecL dec[ND]; static Ln dec_ln;
static f32 *mv_emb, *par_emb, *hole_emb, *ci_emb, *val_w, *ord_emb, *lastord_emb, *rel_bias, *w_mv, *b_mv, *w_pq, *w_pk;
static int MT[64], ARITY[64], CH[64][3], PIDX[64];
static f32 SINT[TMAXC + SMAXC][D];
static Attn rd_attn(void) { Attn a; a.wq = take(D * D); a.wk = take(D * D); a.wv = take(D * D); a.wo = take(D * D); return a; }
static Ffn rd_ffn(void) { Ffn f; f.w1 = take(D * FF); f.b1 = take(FF); f.w2 = take(FF * D); f.b2 = take(D); return f; }
static Ln rd_ln(void) { Ln l; l.g = take(D); l.b = take(D); return l; }
static void load(const char *path) {
  FILE *fp = fopen(path, "rb"); if (!fp) { perror("weights"); exit(1); }
  int32_t hdr[16]; if (fread(hdr, 4, 16, fp) != 16) exit(1);
  if (hdr[0] != D || hdr[1] != H || hdr[2] != DH || hdr[3] != FF || hdr[4] != NE || hdr[5] != ND) { fprintf(stderr, "config mismatch\n"); exit(1); }
  NM_ = hdr[6]; LITID_ = hdr[7];
  int32_t tab[64 * 7]; if (fread(tab, 4, NM_ * 7, fp) != (size_t)NM_ * 7) exit(1);
  for (int m = 0; m < NM_; m++) { MT[m] = tab[m * 7]; ARITY[m] = tab[m * 7 + 1]; CH[m][0] = tab[m * 7 + 2]; CH[m][1] = tab[m * 7 + 3]; CH[m][2] = tab[m * 7 + 4]; PIDX[m] = tab[m * 7 + 5]; }
  fseek(fp, 0, SEEK_END); long sz = ftell(fp); long off = 64 + NM_ * 7 * 4; fseek(fp, off, SEEK_SET);
  W = malloc(sz - off); if (fread(W, 1, sz - off, fp) != (size_t)(sz - off)) exit(1); fclose(fp);
  wpos = 0; emb = take(NV * D);
  for (int l = 0; l < NE; l++) { enc[l].a = rd_attn(); enc[l].f = rd_ffn(); enc[l].l1 = rd_ln(); enc[l].l2 = rd_ln(); }
  enc_ln = rd_ln();
  for (int l = 0; l < ND; l++) { dec[l].sa = rd_attn(); dec[l].ca = rd_attn(); dec[l].f = rd_ffn(); dec[l].l1 = rd_ln(); dec[l].l2 = rd_ln(); dec[l].l3 = rd_ln(); }
  dec_ln = rd_ln();
  mv_emb = take((NM_ + 1) * D); par_emb = take((NM_ + 1) * D); hole_emb = take(2 * D); ci_emb = take(3 * D); val_w = take(6 * D);
  ord_emb = take(MAXORD * D); lastord_emb = take((MAXORD + 1) * D); rel_bias = take(33);
  w_mv = take(D * NM_); b_mv = take(NM_); w_pq = take(D * D); w_pk = take(D * D);
  if ((long)(wpos * 4) != sz - off) { fprintf(stderr, "weight size mismatch %zu vs %ld\n", wpos * 4, sz - off); exit(1); }
  for (int p = 0; p < TMAXC + SMAXC; p++) for (int i = 0; i < D / 2; i++) { double a = p / pow(10000.0, 2.0 * i / D); SINT[p][i] = (f32)sin(a); SINT[p][i + D / 2] = (f32)cos(a); }
}
// out[j] = sum_i x[i] * M[i*n + j]    (register blocked, AVX-512)
static inline void vm(const f32 *x, const f32 *M, int k, int n, f32 *out) {
  if ((n & 15) == 0) {
    for (int j0 = 0; j0 < n; j0 += 64) {
      int nb = (n - j0) >= 64 ? 4 : (n - j0) / 16;
      __m512 a0 = _mm512_setzero_ps(), a1 = a0, a2 = a0, a3 = a0;
      if (nb == 4) {
        for (int i = 0; i < k; i++) { __m512 xi = _mm512_set1_ps(x[i]); const f32 *r = M + (size_t)i * n + j0;
          a0 = _mm512_fmadd_ps(xi, _mm512_loadu_ps(r), a0); a1 = _mm512_fmadd_ps(xi, _mm512_loadu_ps(r + 16), a1);
          a2 = _mm512_fmadd_ps(xi, _mm512_loadu_ps(r + 32), a2); a3 = _mm512_fmadd_ps(xi, _mm512_loadu_ps(r + 48), a3); }
        _mm512_storeu_ps(out + j0, a0); _mm512_storeu_ps(out + j0 + 16, a1); _mm512_storeu_ps(out + j0 + 32, a2); _mm512_storeu_ps(out + j0 + 48, a3);
      } else {
        for (int b = 0; b < nb; b++) { __m512 a = _mm512_setzero_ps(); for (int i = 0; i < k; i++) a = _mm512_fmadd_ps(_mm512_set1_ps(x[i]), _mm512_loadu_ps(M + (size_t)i * n + j0 + 16 * b), a); _mm512_storeu_ps(out + j0 + 16 * b, a); }
      }
    }
  } else {
    for (int j = 0; j < n; j++) out[j] = 0;
    for (int i = 0; i < k; i++) { f32 xi = x[i]; const f32 *row = M + (size_t)i * n; for (int j = 0; j < n; j++) out[j] += xi * row[j]; }
  }
}
static inline __m512 vexp(__m512 x) {
  x = _mm512_max_ps(x, _mm512_set1_ps(-87.0f)); x = _mm512_min_ps(x, _mm512_set1_ps(88.0f));
  __m512 t = _mm512_mul_ps(x, _mm512_set1_ps(1.4426950408889634f));
  __m512 n = _mm512_roundscale_ps(t, _MM_FROUND_TO_NEAREST_INT | _MM_FROUND_NO_EXC);
  __m512 f = _mm512_sub_ps(t, n);
  __m512 p = _mm512_set1_ps(1.5403530461e-4f);
  p = _mm512_fmadd_ps(p, f, _mm512_set1_ps(1.3333558146e-3f)); p = _mm512_fmadd_ps(p, f, _mm512_set1_ps(9.618129107e-3f));
  p = _mm512_fmadd_ps(p, f, _mm512_set1_ps(5.550410866e-2f)); p = _mm512_fmadd_ps(p, f, _mm512_set1_ps(2.402265069e-1f));
  p = _mm512_fmadd_ps(p, f, _mm512_set1_ps(6.931471805e-1f)); p = _mm512_fmadd_ps(p, f, _mm512_set1_ps(1.0f));
  return _mm512_scalef_ps(p, n);
}
static inline __m512 vgelu(__m512 x) {
  __m512 x3 = _mm512_mul_ps(_mm512_mul_ps(x, x), x);
  __m512 z = _mm512_mul_ps(_mm512_set1_ps(0.7978845608028654f), _mm512_fmadd_ps(_mm512_set1_ps(0.044715f), x3, x));
  z = _mm512_max_ps(_mm512_min_ps(z, _mm512_set1_ps(15.0f)), _mm512_set1_ps(-15.0f));
  __m512 e = vexp(_mm512_add_ps(z, z));
  __m512 th = _mm512_sub_ps(_mm512_set1_ps(1.0f), _mm512_div_ps(_mm512_set1_ps(2.0f), _mm512_add_ps(e, _mm512_set1_ps(1.0f))));
  return _mm512_mul_ps(_mm512_mul_ps(_mm512_set1_ps(0.5f), x), _mm512_add_ps(_mm512_set1_ps(1.0f), th));
}

#define FM(a, x, w) a = _mm512_fmadd_ps(x, w, a)
static inline void mm_blk(const f32 *X, int xs, const f32 *W, int k, int n, f32 *O, int os) {   // 4 rows x 64 columns
  __m512 a00 = _mm512_setzero_ps(), a01 = a00, a02 = a00, a03 = a00, a10 = a00, a11 = a00, a12 = a00, a13 = a00, a20 = a00, a21 = a00, a22 = a00, a23 = a00, a30 = a00, a31 = a00, a32 = a00, a33 = a00;
  const f32 *x0 = X, *x1 = X + xs, *x2 = X + 2 * xs, *x3 = X + 3 * xs;
  for (int i = 0; i < k; i++) {
    const f32 *r = W + (size_t)i * n; __m512 w0 = _mm512_loadu_ps(r), w1 = _mm512_loadu_ps(r + 16), w2 = _mm512_loadu_ps(r + 32), w3 = _mm512_loadu_ps(r + 48);
    __m512 x = _mm512_set1_ps(x0[i]); FM(a00, x, w0); FM(a01, x, w1); FM(a02, x, w2); FM(a03, x, w3);
    x = _mm512_set1_ps(x1[i]); FM(a10, x, w0); FM(a11, x, w1); FM(a12, x, w2); FM(a13, x, w3);
    x = _mm512_set1_ps(x2[i]); FM(a20, x, w0); FM(a21, x, w1); FM(a22, x, w2); FM(a23, x, w3);
    x = _mm512_set1_ps(x3[i]); FM(a30, x, w0); FM(a31, x, w1); FM(a32, x, w2); FM(a33, x, w3);
  }
  _mm512_storeu_ps(O, a00); _mm512_storeu_ps(O + 16, a01); _mm512_storeu_ps(O + 32, a02); _mm512_storeu_ps(O + 48, a03);
  O += os; _mm512_storeu_ps(O, a10); _mm512_storeu_ps(O + 16, a11); _mm512_storeu_ps(O + 32, a12); _mm512_storeu_ps(O + 48, a13);
  O += os; _mm512_storeu_ps(O, a20); _mm512_storeu_ps(O + 16, a21); _mm512_storeu_ps(O + 32, a22); _mm512_storeu_ps(O + 48, a23);
  O += os; _mm512_storeu_ps(O, a30); _mm512_storeu_ps(O + 16, a31); _mm512_storeu_ps(O + 32, a32); _mm512_storeu_ps(O + 48, a33);
}
// O[T][n] = X[T][k] @ W[k][n]   (n multiple of 64)
static void mm(const f32 *X, int xs, const f32 *W, int k, int n, f32 *O, int os, int T) {
  int t = 0;
  for (; t + 4 <= T; t += 4) for (int j = 0; j < n; j += 64) mm_blk(X + (size_t)t * xs, xs, W + j, k, n, O + (size_t)t * os + j, os);
  for (; t < T; t++) vm(X + (size_t)t * xs, W, k, n, O + (size_t)t * os);
}
static inline void lnorm(const f32 *x, const Ln *l, f32 *o) {   // D == 64
  __m512 v0 = _mm512_loadu_ps(x), v1 = _mm512_loadu_ps(x + 16), v2 = _mm512_loadu_ps(x + 32), v3 = _mm512_loadu_ps(x + 48);
  f32 m = _mm512_reduce_add_ps(_mm512_add_ps(_mm512_add_ps(v0, v1), _mm512_add_ps(v2, v3))) * (1.0f / D); __m512 mv = _mm512_set1_ps(m);
  v0 = _mm512_sub_ps(v0, mv); v1 = _mm512_sub_ps(v1, mv); v2 = _mm512_sub_ps(v2, mv); v3 = _mm512_sub_ps(v3, mv);
  __m512 q = _mm512_mul_ps(v0, v0); q = _mm512_fmadd_ps(v1, v1, q); q = _mm512_fmadd_ps(v2, v2, q); q = _mm512_fmadd_ps(v3, v3, q);
  f32 var = _mm512_reduce_add_ps(q) * (1.0f / D); __m512 r = _mm512_set1_ps(1.0f / sqrtf(var + 1e-5f));
  _mm512_storeu_ps(o, _mm512_fmadd_ps(_mm512_mul_ps(v0, r), _mm512_loadu_ps(l->g), _mm512_loadu_ps(l->b)));
  _mm512_storeu_ps(o + 16, _mm512_fmadd_ps(_mm512_mul_ps(v1, r), _mm512_loadu_ps(l->g + 16), _mm512_loadu_ps(l->b + 16)));
  _mm512_storeu_ps(o + 32, _mm512_fmadd_ps(_mm512_mul_ps(v2, r), _mm512_loadu_ps(l->g + 32), _mm512_loadu_ps(l->b + 32)));
  _mm512_storeu_ps(o + 48, _mm512_fmadd_ps(_mm512_mul_ps(v3, r), _mm512_loadu_ps(l->g + 48), _mm512_loadu_ps(l->b + 48)));
}
static inline void ffn(const f32 *x, const Ffn *f, f32 *o) {
  f32 h[FF] __attribute__((aligned(64))); vm(x, f->w1, D, FF, h);
  for (int j = 0; j < FF; j += 16) _mm512_storeu_ps(h + j, vgelu(_mm512_add_ps(_mm512_loadu_ps(h + j), _mm512_loadu_ps(f->b1 + j))));
  vm(h, f->w2, FF, D, o); for (int j = 0; j < D; j += 16) _mm512_storeu_ps(o + j, _mm512_add_ps(_mm512_loadu_ps(o + j), _mm512_loadu_ps(f->b2 + j)));
}
// attention of one query over n keys/values (each D wide), all heads.  DH must be 16.
static inline void attend(const f32 *q, const f32 *K, const f32 *V, int n, f32 *o) {
  const f32 sc = 1.0f / sqrtf((f32)DH);
  for (int h = 0; h < H; h++) {
    f32 s[TMAXC + 16] __attribute__((aligned(64))); __m512 qv = _mm512_loadu_ps(q + h * DH); f32 mx = -1e30f;
    for (int t = 0; t < n; t++) { f32 a = _mm512_reduce_add_ps(_mm512_mul_ps(qv, _mm512_loadu_ps(K + (size_t)t * D + h * DH))) * sc; s[t] = a; if (a > mx) mx = a; }
    __m512 mxv = _mm512_set1_ps(mx); __m512 zs = _mm512_setzero_ps();
    for (int t = 0; t < n; t += 16) { __mmask16 mk = (n - t) >= 16 ? 0xFFFF : (__mmask16)((1u << (n - t)) - 1); __m512 e = vexp(_mm512_sub_ps(_mm512_maskz_loadu_ps(mk, s + t), mxv)); e = _mm512_maskz_mov_ps(mk, e); _mm512_mask_storeu_ps(s + t, mk, e); zs = _mm512_add_ps(zs, e); }
    f32 inv = 1.0f / _mm512_reduce_add_ps(zs); __m512 acc = _mm512_setzero_ps();
    for (int t = 0; t < n; t++) acc = _mm512_fmadd_ps(_mm512_set1_ps(s[t]), _mm512_loadu_ps(V + (size_t)t * D + h * DH), acc);
    _mm512_storeu_ps(o + h * DH, _mm512_mul_ps(acc, _mm512_set1_ps(inv)));
  }
}
// attention with the keys stored transposed: KT[(h*DH + d) * kstride + t]; no horizontal sums needed.
static inline void attendT(const f32 *q, const f32 *KT, int kstride, const f32 *V, int n, f32 *o) {
  const f32 sc = 1.0f / sqrtf((f32)DH);
  for (int h = 0; h < H; h++) {
    f32 s[TMAXC + 16] __attribute__((aligned(64))); __m512 mxv = _mm512_set1_ps(-1e30f); __m512 scv = _mm512_set1_ps(sc);
    for (int t0 = 0; t0 < n; t0 += 16) {
      __m512 acc = _mm512_setzero_ps();
      for (int d = 0; d < DH; d++) acc = _mm512_fmadd_ps(_mm512_set1_ps(q[h * DH + d]), _mm512_loadu_ps(KT + (size_t)(h * DH + d) * kstride + t0), acc);
      acc = _mm512_mul_ps(acc, scv); _mm512_storeu_ps(s + t0, acc);
      __mmask16 mk = (n - t0) >= 16 ? 0xFFFF : (__mmask16)((1u << (n - t0)) - 1); mxv = _mm512_mask_max_ps(mxv, mk, mxv, acc);
    }
    __m512 mxs = _mm512_set1_ps(_mm512_reduce_max_ps(mxv)); __m512 zs = _mm512_setzero_ps();
    for (int t = 0; t < n; t += 16) { __mmask16 mk = (n - t) >= 16 ? 0xFFFF : (__mmask16)((1u << (n - t)) - 1); __m512 e = vexp(_mm512_sub_ps(_mm512_loadu_ps(s + t), mxs)); e = _mm512_maskz_mov_ps(mk, e); _mm512_storeu_ps(s + t, e); zs = _mm512_add_ps(zs, e); }
    f32 inv = 1.0f / _mm512_reduce_add_ps(zs); __m512 acc = _mm512_setzero_ps();
    for (int t = 0; t < n; t++) acc = _mm512_fmadd_ps(_mm512_set1_ps(s[t]), _mm512_loadu_ps(V + (size_t)t * D + h * DH), acc);
    _mm512_storeu_ps(o + h * DH, _mm512_mul_ps(acc, _mm512_set1_ps(inv)));
  }
}
static f32 KTe[D][TMAXC + 16], CKT[ND][D][TMAXC + 16], KCT[ND][D][SMAXC + 16];

typedef struct { int T; int32_t tok[TMAXC], eord[TMAXC]; f32 numv[TMAXC]; int32_t ptypes[8]; int root; } Ex;
#define BMAX 64
#define ROWS (BMAX * 48)          // token rows for one batch (functions longer than 48 tokens on average need a smaller batch)
static f32 *XE, *H1, *Qb, *Kb, *Vb, *O1, *HF, *PKb, *CKb[ND], *CVb[ND], *CKTb;
static f32 *KCTb, *VCb;           // per batch element decoder caches
static f32 *w_mv_pad;
static void alloc_all(void) {
  XE = aligned_alloc(64, sizeof(f32) * ROWS * D); H1 = aligned_alloc(64, sizeof(f32) * ROWS * D); Qb = aligned_alloc(64, sizeof(f32) * ROWS * D); Kb = aligned_alloc(64, sizeof(f32) * ROWS * D);
  Vb = aligned_alloc(64, sizeof(f32) * ROWS * D); O1 = aligned_alloc(64, sizeof(f32) * ROWS * D); HF = aligned_alloc(64, sizeof(f32) * ROWS * FF); PKb = aligned_alloc(64, sizeof(f32) * ROWS * D);
  for (int l = 0; l < ND; l++) { CKb[l] = aligned_alloc(64, sizeof(f32) * ROWS * D); CVb[l] = aligned_alloc(64, sizeof(f32) * ROWS * D); }
  CKTb = aligned_alloc(64, sizeof(f32) * ((size_t)ND * D * (ROWS + 16 * BMAX)));
  KCTb = aligned_alloc(64, sizeof(f32) * (size_t)BMAX * ND * D * (SMAXC + 16)); VCb = aligned_alloc(64, sizeof(f32) * (size_t)BMAX * ND * SMAXC * D);
  w_mv_pad = calloc(D * 64, sizeof(f32)); for (int i = 0; i < D; i++) for (int j = 0; j < NM_; j++) w_mv_pad[i * 64 + j] = w_mv[i * NM_ + j];
}
static f32 KTe[D][TMAXC + 16];
// encode B functions together: all their tokens are rows of one matrix, so every weight matrix is read once for the whole batch.
static int off_[BMAX]; static size_t cktoff[BMAX];
static void encode_batch(Ex **e, int B) {
  int R = 0; size_t co = 0;
  for (int b = 0; b < B; b++) { off_[b] = R; R += e[b]->T; cktoff[b] = co; co += (size_t)ND * D * (e[b]->T + 16); }
  int Rp = (R + 3) & ~3; if (Rp > ROWS) { fprintf(stderr, "batch too large in tokens\n"); exit(1); }
  for (int b = 0; b < B; b++) for (int t = 0; t < e[b]->T; t++) { f32 *x = XE + (size_t)(off_[b] + t) * D; for (int j = 0; j < D; j++) x[j] = emb[e[b]->tok[t] * D + j] + SINT[t][j] + (e[b]->tok[t] == 6 ? ord_emb[e[b]->eord[t] * D + j] : 0.0f); }
  for (int r = R; r < Rp; r++) for (int j = 0; j < D; j++) XE[(size_t)r * D + j] = 0;
  for (int l = 0; l < NE; l++) {
    for (int r = 0; r < Rp; r++) lnorm(XE + (size_t)r * D, &enc[l].l1, H1 + (size_t)r * D);
    mm(H1, D, enc[l].a.wq, D, D, Qb, D, Rp); mm(H1, D, enc[l].a.wk, D, D, Kb, D, Rp); mm(H1, D, enc[l].a.wv, D, D, Vb, D, Rp);
    for (int b = 0; b < B; b++) {
      int T = e[b]->T, o = off_[b];
      for (int t = 0; t < T; t++) for (int j = 0; j < D; j++) KTe[j][t] = Kb[(size_t)(o + t) * D + j];
      for (int t = 0; t < T; t++) attendT(Qb + (size_t)(o + t) * D, &KTe[0][0], TMAXC + 16, Vb + (size_t)o * D, T, O1 + (size_t)(o + t) * D);
    }
    mm(O1, D, enc[l].a.wo, D, D, H1, D, Rp);
    for (int r = 0; r < Rp * D; r++) XE[r] += H1[r];
    for (int r = 0; r < Rp; r++) lnorm(XE + (size_t)r * D, &enc[l].l2, H1 + (size_t)r * D);
    mm(H1, D, enc[l].f.w1, D, FF, HF, FF, Rp);
    for (int r = 0; r < Rp; r++) for (int j = 0; j < FF; j += 16) _mm512_storeu_ps(HF + (size_t)r * FF + j, vgelu(_mm512_add_ps(_mm512_loadu_ps(HF + (size_t)r * FF + j), _mm512_loadu_ps(enc[l].f.b1 + j))));
    mm(HF, FF, enc[l].f.w2, FF, D, H1, D, Rp);
    for (int r = 0; r < Rp; r++) for (int j = 0; j < D; j++) XE[(size_t)r * D + j] += H1[(size_t)r * D + j] + enc[l].f.b2[j];
  }
  for (int r = 0; r < Rp; r++) { f32 h[D]; lnorm(XE + (size_t)r * D, &enc_ln, h); memcpy(XE + (size_t)r * D, h, sizeof h); }
  mm(XE, D, w_pk, D, D, PKb, D, Rp);
  for (int l = 0; l < ND; l++) {
    mm(XE, D, dec[l].ca.wk, D, D, CKb[l], D, Rp); mm(XE, D, dec[l].ca.wv, D, D, CVb[l], D, Rp);
    for (int b = 0; b < B; b++) { int T = e[b]->T, o = off_[b]; f32 *ck = CKTb + cktoff[b] + (size_t)l * D * (T + 16); for (int t = 0; t < T; t++) for (int j = 0; j < D; j++) ck[(size_t)j * (T + 16) + t] = CKb[l][(size_t)(o + t) * D + j]; }
  }
}
// decode B functions in lock step; every weight matrix is read once per step for all of them
static void decode_batch(Ex **e, int B, int32_t (*om)[SMAXC], int32_t (*op)[SMAXC], int *len) {
  int sp[BMAX], st_t[BMAX][SMAXC], st_p[BMAX][SMAXC], st_c[BMAX][SMAXC], prev_move[BMAX], last1[BMAX]; f32 prev_val[BMAX];
  for (int b = 0; b < B; b++) { sp[b] = 1; st_t[b][0] = e[b]->root; st_p[b][0] = NM_; st_c[b][0] = 0; prev_move[b] = NM_; last1[b] = 0; prev_val[b] = 0; len[b] = 0; for (int k = 0; k < SMAXC; k++) { om[b][k] = -1; op[b][k] = -1; } }
  static f32 Xa[BMAX + 4][D], Ha[BMAX + 4][D], Qa[BMAX + 4][D], Ka[BMAX + 4][D], Va[BMAX + 4][D], Oa[BMAX + 4][D], Pa[BMAX + 4][D], HFa[BMAX + 4][FF], MV[BMAX + 4][64], PQ[BMAX + 4][D];
  int act[BMAX]; const f32 sdh = 1.0f / sqrtf((f32)D);
  for (int i = 0; i < SMAXC; i++) {
    int A = 0; for (int b = 0; b < B; b++) if (sp[b] > 0) act[A++] = b;
    if (A == 0) break;
    int Ap = (A + 3) & ~3;
    for (int a = 0; a < Ap; a++) {
      if (a >= A) { memset(Xa[a], 0, sizeof Xa[a]); continue; }
      int b = act[a]; int hole = st_t[b][sp[b] - 1], par = st_p[b][sp[b] - 1], ci = st_c[b][sp[b] - 1];
      for (int j = 0; j < D; j++) Xa[a][j] = mv_emb[prev_move[b] * D + j] + par_emb[par * D + j] + hole_emb[hole * D + j] + ci_emb[ci * D + j] + lastord_emb[last1[b] * D + j] + SINT[i][j];
      if (prev_move[b] == LITID_) { f32 v = prev_val[b]; f32 ab = fabsf(v); f32 vf[6] = {1.0f, v == 0, v == 1, log1pf(ab) / 10.0f, v != floorf(v), ab >= 256}; for (int k = 0; k < 6; k++) for (int j = 0; j < D; j++) Xa[a][j] += vf[k] * val_w[k * D + j]; }
    }
    for (int l = 0; l < ND; l++) {
      for (int a = 0; a < Ap; a++) lnorm(Xa[a], &dec[l].l1, Ha[a]);
      mm(&Ha[0][0], D, dec[l].sa.wq, D, D, &Qa[0][0], D, Ap); mm(&Ha[0][0], D, dec[l].sa.wk, D, D, &Ka[0][0], D, Ap); mm(&Ha[0][0], D, dec[l].sa.wv, D, D, &Va[0][0], D, Ap);
      for (int a = 0; a < A; a++) {
        int b = act[a]; f32 *kct = KCTb + ((size_t)b * ND + l) * D * (SMAXC + 16); f32 *vc = VCb + ((size_t)b * ND + l) * SMAXC * D;
        for (int j = 0; j < D; j++) kct[(size_t)j * (SMAXC + 16) + i] = Ka[a][j];
        memcpy(vc + (size_t)i * D, Va[a], sizeof(f32) * D);
        attendT(Qa[a], kct, SMAXC + 16, vc, i + 1, Oa[a]);
      }
      mm(&Oa[0][0], D, dec[l].sa.wo, D, D, &Pa[0][0], D, Ap); for (int a = 0; a < Ap; a++) for (int j = 0; j < D; j++) Xa[a][j] += Pa[a][j];
      for (int a = 0; a < Ap; a++) lnorm(Xa[a], &dec[l].l2, Ha[a]);
      mm(&Ha[0][0], D, dec[l].ca.wq, D, D, &Qa[0][0], D, Ap);
      for (int a = 0; a < A; a++) { int b = act[a]; int T = e[b]->T; attendT(Qa[a], CKTb + cktoff[b] + (size_t)l * D * (T + 16), T + 16, CVb[l] + (size_t)off_[b] * D, T, Oa[a]); }
      mm(&Oa[0][0], D, dec[l].ca.wo, D, D, &Pa[0][0], D, Ap); for (int a = 0; a < Ap; a++) for (int j = 0; j < D; j++) Xa[a][j] += Pa[a][j];
      for (int a = 0; a < Ap; a++) lnorm(Xa[a], &dec[l].l3, Ha[a]);
      mm(&Ha[0][0], D, dec[l].f.w1, D, FF, &HFa[0][0], FF, Ap);
      for (int a = 0; a < Ap; a++) for (int j = 0; j < FF; j += 16) _mm512_storeu_ps(&HFa[a][j], vgelu(_mm512_add_ps(_mm512_loadu_ps(&HFa[a][j]), _mm512_loadu_ps(dec[l].f.b1 + j))));
      mm(&HFa[0][0], FF, dec[l].f.w2, FF, D, &Pa[0][0], D, Ap);
      for (int a = 0; a < Ap; a++) for (int j = 0; j < D; j++) Xa[a][j] += Pa[a][j] + dec[l].f.b2[j];
    }
    for (int a = 0; a < Ap; a++) lnorm(Xa[a], &dec_ln, Ha[a]);
    mm(&Ha[0][0], D, w_mv_pad, D, 64, &MV[0][0], 64, Ap); mm(&Ha[0][0], D, w_pq, D, D, &PQ[0][0], D, Ap);
    for (int a = 0; a < A; a++) {
      int b = act[a]; const Ex *ex = e[b]; int hole = st_t[b][sp[b] - 1]; int T = ex->T;
      int best = -1; f32 bv = -1e30f; int is_ptr = 0;
      for (int m = 0; m < NM_; m++) { int ok = (m == LITID_) ? 0 : (PIDX[m] >= 0 ? (ex->ptypes[PIDX[m]] == hole) : (MT[m] == hole)); f32 v = MV[a][m] + b_mv[m]; if (ok && v > bv) { bv = v; best = m; is_ptr = 0; } }
      if (hole == 0) for (int t = 0; t < T; t++) if (ex->tok[t] == 6) {
        const f32 *pk = PKb + (size_t)(off_[b] + t) * D; const f32 *pq = PQ[a];
        __m512 pa = _mm512_mul_ps(_mm512_loadu_ps(pq), _mm512_loadu_ps(pk)); pa = _mm512_fmadd_ps(_mm512_loadu_ps(pq + 16), _mm512_loadu_ps(pk + 16), pa); pa = _mm512_fmadd_ps(_mm512_loadu_ps(pq + 32), _mm512_loadu_ps(pk + 32), pa); pa = _mm512_fmadd_ps(_mm512_loadu_ps(pq + 48), _mm512_loadu_ps(pk + 48), pa); f32 sc = _mm512_reduce_add_ps(pa);
        int r = ex->eord[t] - (last1[b] - 1) + 16; r = r < 0 ? 0 : (r > 32 ? 32 : r);
        sc = sc * sdh + rel_bias[r]; if (sc > bv) { bv = sc; best = t; is_ptr = 1; }
      }
      int move = is_ptr ? LITID_ : best; om[b][i] = move; op[b][i] = is_ptr ? best : -1; len[b] = i + 1;
      if (is_ptr) { last1[b] = ex->eord[best] + 1; prev_val[b] = ex->numv[best]; }
      sp[b]--; for (int c = ARITY[move] - 1; c >= 0; c--) { st_t[b][sp[b]] = CH[move][c]; st_p[b][sp[b]] = move; st_c[b][sp[b]] = c; sp[b]++; }
      prev_move[b] = move;
    }
  }
}
static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }
static int cmpT(const void *a, const void *b) { return ((const Ex *)a)->T - ((const Ex *)b)->T; }
int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: dec_batch weights.bin examples.bin out.bin [reps] [B]\n"); return 1; }
  load(argv[1]); alloc_all(); int reps = argc > 4 ? atoi(argv[4]) : 1; int B = argc > 5 ? atoi(argv[5]) : 16; if (B > BMAX) B = BMAX;
  FILE *fp = fopen(argv[2], "rb"); int32_t n; if (fread(&n, 4, 1, fp) != 1) return 1;
  Ex *ex = malloc(sizeof(Ex) * n);
  for (int k = 0; k < n; k++) {
    Ex *e = &ex[k]; memset(e, 0, sizeof *e); int32_t T, root; if (fread(&T, 4, 1, fp) != 1) return 1; e->T = T;
    if (fread(e->tok, 4, T, fp) != (size_t)T || fread(e->eord, 4, T, fp) != (size_t)T || fread(e->numv, 4, T, fp) != (size_t)T || fread(e->ptypes, 4, 8, fp) != 8 || fread(&root, 4, 1, fp) != 1) return 1;
    e->root = root;
  }
  fclose(fp);
  // order: sorted by length so that the functions of one batch finish at about the same time (the order of the output file is restored)
  int *ord = malloc(sizeof(int) * n); for (int k = 0; k < n; k++) ord[k] = k;
  for (int a = 1; a < n; a++) { int v = ord[a]; int c = a - 1; while (c >= 0 && ex[ord[c]].T > ex[v].T) { ord[c + 1] = ord[c]; c--; } ord[c + 1] = v; }
  int32_t (*om)[SMAXC] = malloc(sizeof(int32_t) * SMAXC * n), (*op)[SMAXC] = malloc(sizeof(int32_t) * SMAXC * n); int *len = malloc(sizeof(int) * n);
  double best = 1e9; long total_moves = 0; double TE = 0, TD = 0;
  for (int r = 0; r < reps; r++) {
    double t0 = now(); total_moves = 0;
    for (int s = 0; s < n; s += B) {
      int m = n - s < B ? n - s : B; Ex *eb[BMAX]; int32_t (*omb)[SMAXC] = malloc(sizeof(int32_t) * SMAXC * m), (*opb)[SMAXC] = malloc(sizeof(int32_t) * SMAXC * m); int lb[BMAX];
      int toks = 0; int mm_ = 0; for (int b = 0; b < m; b++) { if (toks + ex[ord[s + b]].T > ROWS - 4) break; toks += ex[ord[s + b]].T; mm_++; }
      if (mm_ < m) { fprintf(stderr, "batch needs fewer functions (token rows)\n"); return 1; }
      for (int b = 0; b < m; b++) eb[b] = &ex[ord[s + b]];
      double ta = now(); encode_batch(eb, m); double tb = now(); decode_batch(eb, m, omb, opb, lb); double tc = now(); TE += tb - ta; TD += tc - tb;
      for (int b = 0; b < m; b++) { int k = ord[s + b]; len[k] = lb[b]; memcpy(om[k], omb[b], sizeof(int32_t) * SMAXC); memcpy(op[k], opb[b], sizeof(int32_t) * SMAXC); total_moves += lb[b]; }
      free(omb); free(opb);
    }
    double all = now() - t0; if (all < best) best = all;
  }
  FILE *fo = fopen(argv[3], "wb"); fwrite(&n, 4, 1, fo); for (int k = 0; k < n; k++) { fwrite(&len[k], 4, 1, fo); fwrite(om[k], 4, len[k], fo); fwrite(op[k], 4, len[k], fo); } fclose(fo);
  printf("   (encoder %.1f us per function, decoder %.2f us per move, averaged over all repetitions)\n", 1e6 * TE / reps / n, 1e6 * TD / reps / total_moves);
  printf("batch of %d | functions %d moves %ld | per function: %.1f us | per move (all in, encoder included): %.2f us\n", B, n, total_moves, 1e6 * best / n, 1e6 * best / total_moves);
  return 0;
}
