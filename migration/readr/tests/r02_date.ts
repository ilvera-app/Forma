// MUST REFUSE: the answer depends on today's date
export function ageFrom(birthYear: number): number {
  return new Date().getFullYear() - birthYear;
}

export function stamp(label: string): string {
  return label + '@' + Date.now();
}
