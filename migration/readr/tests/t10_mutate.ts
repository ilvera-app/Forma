// functions that change their inputs (the change is part of the behaviour)
export function pushAll(arr: number[], items: number[]): number {
  for (const x of items) arr.push(x);
  return arr.length;
}

export function sortInPlace(arr: number[]): number[] {
  return arr.sort();
}

export function sortNumeric(arr: number[]): void {
  arr.sort((a, b) => a - b);
}

export function removeAt(arr: string[], i: number): string | undefined {
  if (i < 0 || i >= arr.length) return undefined;
  return arr.splice(i, 1)[0];
}

export function fillZero(arr: number[]): void {
  for (let i = 0; i < arr.length; i++) if (Number.isNaN(arr[i])) arr[i] = 0;
}
