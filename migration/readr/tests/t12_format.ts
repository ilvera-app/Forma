// formatting numbers as text
const UNITS = ['B', 'KB', 'MB', 'GB', 'TB'];

export function formatMoney(x: number): string {
  if (!Number.isFinite(x)) return 'n/a';
  const neg = x < 0;
  const s = Math.abs(x).toFixed(2);
  return (neg ? '-$' : '$') + s;
}

export function pad2(n: number): string {
  return String(n).padStart(2, '0');
}

export function formatDuration(ms: number): string {
  if (!(ms >= 0)) return 'invalid';
  const total = Math.floor(ms / 1000);
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  return h > 0 ? `${h}:${pad2(m)}:${pad2(s)}` : `${m}:${pad2(s)}`;
}

export function formatBytes(n: number): string {
  let i = 0;
  let v = n;
  while (v >= 1024 && i < UNITS.length - 1) { v /= 1024; i++; }
  return (i === 0 ? String(v) : v.toFixed(1)) + ' ' + UNITS[i];
}

export function numToText(x: number): string {
  return String(x);
}
