export type Format = 'h' | 'v';
export type Route = { kind: 'home' } | { kind: 'sheet'; id: number } | { kind: 'explorer' };
export function parseRoute(hash: string): Route {
  const path = hash.replace(/^#/, '').split('?')[0];
  if (path.startsWith('/explorar') || /^\/(?:Atlas|Acuicultura|Series|Mitigaci)/.test(path))
    return { kind: 'explorer' };
  const m = path.match(/^\/lamina\/(0[0-5])\/?$/);
  if (m) return { kind: 'sheet', id: Number(m[1]) };
  return { kind: 'home' };
}
export function requestedFormat(search: string, hash: string): Format | null {
  const p =
    new URLSearchParams(hash.split('?')[1] ?? '').get('formato') ??
    new URLSearchParams(search).get('formato');
  return p === 'h' || p === 'v' ? p : null;
}
export const sheetPath = (id: number) => '#/lamina/' + String(id).padStart(2, '0');
