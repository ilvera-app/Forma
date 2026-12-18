// validation
const EMAIL = /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i;
const HEX = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i;
const MIN_LEN = 8;

export function isEmail(s: string): boolean { return EMAIL.test(s); }
export function isHexColor(s: string): boolean { return HEX.test(s); }

export function passwordScore(p: string): number {
  let score = 0;
  if (p.length >= MIN_LEN) score++;
  if (p.length >= MIN_LEN * 2) score++;
  if (/[a-z]/.test(p) && /[A-Z]/.test(p)) score++;
  if (/\d/.test(p)) score++;
  if (/[^A-Za-z0-9]/.test(p)) score++;
  return score;
}

export function isBlank(s: string): boolean { return s.trim().length === 0; }
