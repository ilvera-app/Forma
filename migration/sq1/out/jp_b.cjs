const jp = require('C:/Users/ilver/Desktop/AI/rb1/repos/jsonpointer/package/jsonpointer.js');
const o = {a: 1}; const old = jp.set(o, '', 5); console.log('set "" ->', JSON.stringify(o), 'returned', old, 'get "" ->', JSON.stringify(jp.get(o, '')));
const o2 = {a: 1}; jp.set(o2, ['x'], 7); console.log('set [x] ->', JSON.stringify(o2), 'get [x] ->', JSON.stringify(jp.get(o2, ['x'])));
const o3 = {}; jp.set(o3, ['', 'x'], 7); console.log('set ["","x"] ->', JSON.stringify(o3));
