// MUST REFUSE: reads a file (library import). The whole module needs 'fs' at load time.
import { readFileSync } from 'fs';

export function configValue(key: string): string {
  const text = readFileSync('config.txt', 'utf8');
  const line = text.split('\n').find(l => l.startsWith(key + '='));
  return line ? line.slice(key.length + 1) : '';
}
