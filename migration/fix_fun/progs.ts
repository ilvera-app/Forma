// 52 hidden programs with callbacks / returned closures. SHAPES of common real code (map/filter/reduce/find/some/every with callbacks,
// guards, retry, tap, compose, curry, partial, negate, flip, clamp, memo/once/counter). Written by hand: NO source of the 4 measured repos is on disk
// (tsmeasure holds only counts), so these are realistic shapes, not copied repo functions. Literals are from the generic pool.
import type { Prog, FnT } from './ff.ts';
const V = (n: string) => ['var', n], N = (x: number) => ['lit', x], S = (x: string) => ['lit', x];
const call = (f: string, ...a: any[]) => ['call', V(f), ...a];
const F = (fn: string[], ret: string): FnT => ({ fn, ret });
const LN = { list: 'num' }, LS = { list: 'str' };
const add = (a: any, b: any) => ['add', a, b], lt = (a: any, b: any) => ['lt', a, b];
export const PROGS: Prog[] = [
  // ----- callbacks IN -----
  { name: 'map_cb', params: [['l', LN], ['f', F(['num'], 'num')]], ret: LN, body: ['map', V('l'), 'x', call('f', V('x'))] },
  { name: 'filter_cb', params: [['l', LN], ['p', F(['num'], 'bool')]], ret: LN, body: ['filter', V('l'), 'x', call('p', V('x'))] },
  { name: 'map_cb_add', params: [['l', LN], ['f', F(['num'], 'num')], ['n', 'num']], ret: LN, body: ['map', V('l'), 'x', add(call('f', V('x')), V('n'))] },
  { name: 'reduce_cb', params: [['l', LN], ['init', 'num'], ['f', F(['num', 'num'], 'num')]], ret: 'num', body: ['fold', V('l'), V('init'), 'a', 'x', call('f', V('a'), V('x'))] },
  { name: 'some_cb', params: [['l', LN], ['p', F(['num'], 'bool')]], ret: 'bool', body: ['any', V('l'), 'x', call('p', V('x'))] },
  { name: 'every_cb', params: [['l', LN], ['p', F(['num'], 'bool')]], ret: 'bool', body: ['all', V('l'), 'x', call('p', V('x'))] },
  { name: 'find_cb', params: [['l', LN], ['p', F(['num'], 'bool')], ['d', 'num']], ret: 'num', body: ['find', V('l'), 'x', call('p', V('x')), V('d')] },
  { name: 'count_if', params: [['l', LN], ['p', F(['num'], 'bool')]], ret: 'num', body: ['fold', V('l'), N(0), 'a', 'x', ['if', call('p', V('x')), add(V('a'), N(1)), V('a')]] },
  { name: 'map_str_cb', params: [['l', LS], ['f', F(['str'], 'str')]], ret: LS, body: ['map', V('l'), 's', call('f', V('s'))] },
  { name: 'filter_not', params: [['l', LN], ['p', F(['num'], 'bool')]], ret: LN, body: ['filter', V('l'), 'x', ['not', call('p', V('x'))]] },
  { name: 'tap', params: [['x', 'num'], ['f', F(['num'], 'num')]], ret: 'num', body: ['seq', call('f', V('x')), V('x')] },
  { name: 'or_else_thunk', params: [['x', 'num'], ['f', F([], 'num')]], ret: 'num', body: ['if', ['eq', V('x'), N(0)], call('f'), V('x')] },
  { name: 'retry3', params: [['f', F([], 'bool')]], ret: 'num', body: ['firstidx', N(3), 'i', call('f')] },
  { name: 'both', params: [['a', 'num'], ['p', F(['num'], 'bool')], ['q', F(['num'], 'bool')]], ret: 'bool', body: ['and', call('p', V('a')), call('q', V('a'))] },
  { name: 'either', params: [['a', 'num'], ['p', F(['num'], 'bool')], ['q', F(['num'], 'bool')]], ret: 'bool', body: ['or', call('p', V('a')), call('q', V('a'))] },
  { name: 'apply_twice', params: [['x', 'num'], ['f', F(['num'], 'num')]], ret: 'num', body: call('f', call('f', V('x'))) },
  { name: 'pipe2', params: [['x', 'num'], ['f', F(['num'], 'num')], ['g', F(['num'], 'num')]], ret: 'num', body: call('g', call('f', V('x'))) },
  { name: 'map_cb_double_arg', params: [['l', LN], ['f', F(['num'], 'num')]], ret: LN, body: ['map', V('l'), 'x', call('f', ['mul', V('x'), N(2)])] },
  { name: 'guarded_call', params: [['x', 'num'], ['p', F(['num'], 'bool')], ['f', F(['num'], 'num')], ['d', 'num']], ret: 'num', body: ['if', call('p', V('x')), call('f', V('x')), V('d')] },
  { name: 'sum_by', params: [['l', LN], ['f', F(['num'], 'num')]], ret: 'num', body: ['fold', V('l'), N(0), 'a', 'x', add(V('a'), call('f', V('x')))] },
  { name: 'max_by', params: [['l', LN], ['f', F(['num'], 'num')]], ret: 'num', body: ['fold', V('l'), N(0), 'a', 'x', ['if', lt(V('a'), call('f', V('x'))), call('f', V('x')), V('a')]] },
  { name: 'filter_then_map', params: [['l', LN], ['p', F(['num'], 'bool')]], ret: LN, body: ['map', ['filter', V('l'), 'x', call('p', V('x'))], 'y', add(V('y'), N(1))] },
  { name: 'find_index', params: [['l', LN], ['p', F(['num'], 'bool')]], ret: 'num', body: ['firstidx', ['llen', V('l')], 'i', call('p', ['lget', V('l'), V('i'), N(0)])] },
  { name: 'on_error', params: [['x', 'num'], ['h', F(['str'], 'num')]], ret: 'num', body: ['if', lt(V('x'), N(0)), call('h', S('neg')), V('x')] },
  { name: 'log_then', params: [['msg', 'str'], ['log', F(['str'], 'num')]], ret: 'str', body: ['seq', call('log', ['cat', S('[info] '), V('msg')]), V('msg')] },
  { name: 'for_each_count', params: [['l', LN], ['f', F(['num'], 'num')]], ret: 'num', body: ['fold', V('l'), N(0), 'a', 'x', ['seq', call('f', V('x')), add(V('a'), N(1))]] },
  { name: 'map_pred_and_lt', params: [['l', LN], ['p', F(['num'], 'bool')], ['n', 'num']], ret: { list: 'bool' } as any, body: ['map', V('l'), 'x', ['and', call('p', V('x')), lt(V('x'), V('n'))]] },
  { name: 'any_of_two', params: [['l', LN], ['p', F(['num'], 'bool')], ['q', F(['num'], 'bool')]], ret: 'bool', body: ['any', V('l'), 'x', ['or', call('p', V('x')), call('q', V('x'))]] },
  { name: 'call_with_len', params: [['s', 'str'], ['f', F(['num'], 'str')]], ret: 'str', body: call('f', ['slen', V('s')]) },
  { name: 'select_thunk', params: [['c', 'bool'], ['f', F([], 'num')], ['g', F([], 'num')]], ret: 'num', body: ['if', V('c'), call('f'), call('g')] },
  { name: 'cb2_str', params: [['s', 'str'], ['t', 'str'], ['f', F(['str', 'str'], 'bool')]], ret: 'bool', body: call('f', V('s'), V('t')) },
  { name: 'sum_two_calls', params: [['x', 'num'], ['f', F(['num'], 'num')]], ret: 'num', body: add(call('f', V('x')), call('f', add(V('x'), N(1)))) },
  { name: 'zero_if_neg', params: [['x', 'num'], ['f', F(['num'], 'num')]], ret: 'num', body: ['if', lt(call('f', V('x')), N(0)), N(0), call('f', V('x'))] },
  { name: 'first_failing', params: [['n', 'num'], ['f', F(['num'], 'bool')]], ret: 'num', body: ['firstidx', V('n'), 'i', ['not', call('f', V('i'))]] },
  // ----- function OUT (returned closures); probeTypes = argument types of the returned function -----
  { name: 'make_adder', params: [['a', 'num']], ret: F(['num'], 'num'), body: ['lam', [['y', 'num']], add(V('a'), V('y'))] },
  { name: 'compose', params: [['f', F(['num'], 'num')], ['g', F(['num'], 'num')]], ret: F(['num'], 'num'), body: ['lam', [['x', 'num']], call('f', call('g', V('x')))] },
  { name: 'partial1', params: [['f', F(['num', 'num'], 'num')], ['a', 'num']], ret: F(['num'], 'num'), body: ['lam', [['y', 'num']], call('f', V('a'), V('y'))] },
  { name: 'negate_pred', params: [['p', F(['num'], 'bool')]], ret: F(['num'], 'bool'), body: ['lam', [['x', 'num']], ['not', call('p', V('x'))]] },
  { name: 'and_also', params: [['p', F(['num'], 'bool')], ['q', F(['num'], 'bool')]], ret: F(['num'], 'bool'), body: ['lam', [['x', 'num']], ['and', call('p', V('x')), call('q', V('x'))]] },
  { name: 'constant_fn', params: [['a', 'num']], ret: F(['num'], 'num'), body: ['lam', [['y', 'num']], V('a')] },
  { name: 'greater_than', params: [['t', 'num']], ret: F(['num'], 'bool'), body: ['lam', [['x', 'num']], lt(V('t'), V('x'))] },
  { name: 'prefixer', params: [['p', 'str']], ret: F(['str'], 'str'), body: ['lam', [['s', 'str']], ['cat', V('p'), V('s')]] },
  { name: 'mapper_maker', params: [['f', F(['num'], 'num')]], ret: F(['LN'], 'LN'), body: ['lam', [['l', LN]], ['map', V('l'), 'x', call('f', V('x'))]] },
  { name: 'with_default', params: [['f', F(['num'], 'num')], ['d', 'num']], ret: F(['num'], 'num'), body: ['lam', [['x', 'num']], ['if', ['eq', call('f', V('x')), N(0)], V('d'), call('f', V('x'))]] },
  { name: 'flip2', params: [['f', F(['num', 'num'], 'num')]], ret: F(['num', 'num'], 'num'), body: ['lam', [['a', 'num'], ['b', 'num']], call('f', V('b'), V('a'))] },
  { name: 'clamp_maker', params: [['lo', 'num'], ['hi', 'num']], ret: F(['num'], 'num'), body: ['lam', [['x', 'num']], ['if', lt(V('x'), V('lo')), V('lo'), ['if', lt(V('hi'), V('x')), V('hi'), V('x')]]] },
  { name: 'tapper', params: [['log', F(['num'], 'num')]], ret: F(['num'], 'num'), body: ['lam', [['x', 'num']], ['seq', call('log', V('x')), V('x')]] },
  { name: 'lazy_add', params: [['f', F([], 'num')]], ret: F(['num'], 'num'), body: ['lam', [['y', 'num']], add(V('y'), call('f'))] },
  { name: 'pred_and_below', params: [['p', F(['num'], 'bool')], ['n', 'num']], ret: F(['num'], 'bool'), body: ['lam', [['x', 'num']], ['and', call('p', V('x')), lt(V('x'), V('n'))]] },
  // ----- STATE inside the closure (not in the core set: expected "can't", must never be WRONG) -----
  { name: 'once', params: [['f', F([], 'num')]], ret: F([], 'num'), raw: 'let d = false, r; return () => { if (!d) { d = true; r = v_f(); } return r; };' },
  { name: 'counter', params: [['s', 'num']], ret: F([], 'num'), raw: 'let c = v_s; return () => c++;' },
  { name: 'memoize', params: [['f', F(['num'], 'num')]], ret: F(['num'], 'num'), raw: 'const m = new Map(); return (x) => { if (!m.has(x)) m.set(x, v_f(x)); return m.get(x); };' },
];
export const STATEFUL = new Set(['once', 'counter', 'memoize']);
