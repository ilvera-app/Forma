// MUST REFUSE: environment variables and timers
declare const process: { env: Record<string, string | undefined> };
declare function setTimeout(f: () => void, ms: number): number;

export function homeDir(): string {
  return process.env.HOME ?? '/';
}

export function later(ms: number): number {
  return setTimeout(() => {}, ms);
}
