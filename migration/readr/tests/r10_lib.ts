// MUST REFUSE: uses a library that is not part of the module
import { chunk } from 'lodash';
import * as path from 'path';

export function pairs(a: number[]): number[][] {
  return chunk(a, 2);
}

export function baseName(p: string): string {
  return path.basename(p);
}
