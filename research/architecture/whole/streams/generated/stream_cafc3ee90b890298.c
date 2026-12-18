/* Numeric transition program. The table is a learned artifact. */
#include <stddef.h>
#include <stdint.h>
#ifdef _WIN32
# define API __declspec(dllexport)
#else
# define API
#endif
enum { STATES=12, CLASSES=14 };
static const uint8_t letter[256] = {0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,4,3,3,3,3,5,5,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,7,8,8,8,8,8,8,8,8,8,8,8,8,9,8,10,11,12,12,12,13,5,5,5,5,5,5,5,5,5,5,5};
static const uint8_t final[STATES] = {1,1,0,0,1,1,0,0,0,0,0,0};
static const uint8_t fixed[STATES] = {0,0,1,0,0,0,0,0,0,0,0,0};
static const uint8_t next_state[STATES][CLASSES] = {
    {1,2,2,2,2,2,3,10,6,11,4,8,7,9},
    {1,2,2,2,2,2,3,10,6,11,6,8,7,9},
    {2,2,2,2,2,2,2,2,2,2,2,2,2,2},
    {2,1,1,1,1,2,2,2,2,2,2,2,2,2},
    {2,3,3,3,5,2,2,2,2,2,2,2,2,2},
    {2,1,1,1,1,2,2,2,2,2,2,2,2,2},
    {2,3,3,3,3,2,2,2,2,2,2,2,2,2},
    {2,6,6,6,6,2,2,2,2,2,2,2,2,2},
    {2,2,6,6,6,2,2,2,2,2,2,2,2,2},
    {2,6,2,2,2,2,2,2,2,2,2,2,2,2},
    {2,2,2,3,3,2,2,2,2,2,2,2,2,2},
    {2,3,3,2,2,2,2,2,2,2,2,2,2,2}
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
