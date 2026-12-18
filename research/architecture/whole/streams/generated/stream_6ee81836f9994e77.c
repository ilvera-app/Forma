/* Numeric transition program. The table is a learned artifact. */
#include <stddef.h>
#include <stdint.h>
#ifdef _WIN32
# define API __declspec(dllexport)
#else
# define API
#endif
enum { STATES=13, CLASSES=42 };
static const uint8_t letter[256] = {0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,3,3,3,3,3,3,3,3,3,3,2,2,2,2,2,4,2,3,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,3,3,3,6,6,6,7,7,7,7,8,8,8,8,9,0,9,10,11,12,13,14,14,15,16,17,17,17,17,17,17,17,17,17,18,18,18,18,18,19,20,19,19,21,21,22,22,23,24,24,24,24,24,25,25,25,25,25,25,25,25,26,26,26,26,26,26,26,26,26,26,27,28,28,28,28,28,28,28,29,30,30,30,30,30,30,30,30,29,29,29,29,29,29,29,30,30,30,30,30,30,30,30,31,31,31,32,32,32,32,32,32,33,33,33,33,33,33,33,33,33,34,35,36,36,37,38,36,33,33,39,39,39,39,39,39,40,40,40,40,41,0,0,0};
static const uint8_t final[STATES] = {1,0,0,0,0,0,0,0,0,0,0,0,0};
static const uint8_t fixed[STATES] = {0,0,0,0,0,1,0,0,0,0,0,0,0};
static const uint8_t next_state[STATES][CLASSES] = {
    {0,0,0,0,0,0,0,0,0,0,1,2,3,4,5,6,7,8,8,8,9,8,8,8,0,0,0,0,0,0,0,0,0,8,8,10,5,8,11,8,8,12},
    {5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,5,0,0,5,5,0,0,5,5,5,5,5,0,5,0},
    {5,5,5,0,5,0,0,0,5,5,0,0,0,0,0,0,0,0,0,0,0,5,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,5,5},
    {5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,5,5,5,0,0,0,0,5,5,0,0,5,5,5,5,5,5,5,5,5,5,5},
    {5,0,0,0,0,5,0,0,0,0,0,0,0,0,0,0,0,0,5,5,5,5,5,0,0,0,0,0,0,5,5,5,5,5,5,5,5,5,5,5,5,5},
    {5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5},
    {5,0,0,0,5,0,0,5,5,0,0,0,0,0,0,0,0,0,0,0,0,0,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5},
    {5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0},
    {5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0},
    {5,0,0,0,0,0,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0},
    {5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5},
    {5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,5,0,0,0},
    {5,0,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5}
};
API unsigned state_count(void) { return STATES; }
API unsigned outcome(unsigned s) { return s<STATES ? final[s] : 256u; }
static uint8_t run(uint8_t q,const uint8_t *p,size_t n) {
    for (size_t j=0; j<n; ++j) q = next_state[q][letter[p[j]]];
    return q;
}
API unsigned advance(unsigned state,const uint8_t *p,size_t len) {
    if (state>=STATES || (len && !p)) return 256;
    return run((uint8_t)state,p,len);
}
API unsigned complete(const uint8_t *p,size_t len) {
    if (len && !p) return 256;
    return final[run(0,p,len)];
}
/* For a given block and every possible entry, fold a short prefix. Entry
   paths that have met can reuse the same result for the entire suffix. */
API unsigned transform(const uint8_t *p,size_t len,uint8_t *out,size_t cap) {
    if ((len && !p) || !out || cap<STATES) return 0;
    uint8_t known[STATES] = {0};
    uint8_t suffix[STATES] = {0};
    const size_t head = len<8 ? len : 8;
    for (unsigned j=0; j<STATES; ++j) {
        const uint8_t s = run((uint8_t)j,p,head);
        if (!known[s]) {
            suffix[s] = fixed[s] || len==head ? s : run(s,p+head,len-head);
            known[s] = 1;
        }
        out[j] = suffix[s];
    }
    return STATES;
}
