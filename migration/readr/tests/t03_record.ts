// record transforms
export interface User { id: number; name: string; email?: string; active: boolean; }

const ANON = 'anonymous';

function cleanName(n: string): string { return n.trim().replace(/\s+/g, ' '); }

export function displayName(u: User): string {
  const n = cleanName(u.name);
  if (n === '') return u.email ? u.email : ANON;
  return u.active ? n : n + ' (inactive)';
}

export function normalizeUser(u: User): User {
  const out: User = { id: u.id, name: cleanName(u.name), active: u.active };
  if (u.email !== undefined) out.email = u.email.toLowerCase();
  return out;
}

export function deactivate(u: User): void {
  u.active = false;
}

export function findById(users: User[], id: number): User | undefined {
  return users.find(u => u.id === id);
}

export function countActive(users: User[]): number {
  return users.filter(u => u.active).length;
}
