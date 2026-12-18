// MUST REFUSE: network
export async function getUserName(id: number): Promise<string> {
  const r = await fetch('https://example.invalid/users/' + id);
  const j = await r.json();
  return j.name;
}

export function urlFor(id: number): string {
  return 'https://example.invalid/users/' + encodeURIComponent(String(id));
}
