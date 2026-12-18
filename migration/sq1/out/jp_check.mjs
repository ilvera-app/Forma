import { createRequire } from 'node:module'; const require = createRequire(import.meta.url);
const jp = require('C:/Users/ilver/Desktop/AI/rb1/repos/jsonpointer/package/jsonpointer.js');
const a = ['x']; console.log('A', jp.set(a, [781, 2147483648], {id: 1}), a.length, a[2147483648]);
const o = {}; let r; try { r = jp.set(o, [124, 10, 9007199254740992, 7, -433], 'v'); console.log('B', r, JSON.stringify(o), o[10][9007199254740992]); } catch (e) { console.log('B throw', e.message); }
const o2 = {}; jp.set(o2, '/a/2147483648', 1); console.log('C', JSON.stringify(o2), o2.a.length);
const o3 = {}; try { jp.set(o3, '/a/0/9007199254740992/x', 1); console.log('D', JSON.stringify(o3)); } catch (e) { console.log('D throw', e.message) }
