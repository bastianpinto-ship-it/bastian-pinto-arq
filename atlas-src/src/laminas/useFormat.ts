import { useEffect, useState } from 'react';
import { requestedFormat, type Format } from './routing';
const key = 'cea-sheet-format';
export function useFormat() {
  const [portrait, setPortrait] = useState(
    () => matchMedia('(orientation: portrait), (max-width: 899px)').matches,
  );
  const [pref, setPref] = useState<Format | 'auto'>(() => {
    const query = requestedFormat(location.search, location.hash);
    if (query) return query;
    try {
      const saved = localStorage.getItem(key);
      return saved === 'h' || saved === 'v' ? saved : 'auto';
    } catch {
      return 'auto';
    }
  });
  useEffect(() => {
    const m = matchMedia('(orientation: portrait), (max-width: 899px)'),
      change = () => setPortrait(m.matches),
      hash = () => {
        const f = requestedFormat(location.search, location.hash);
        if (f) setPref(f);
      };
    m.addEventListener('change', change);
    window.addEventListener('hashchange', hash);
    return () => {
      m.removeEventListener('change', change);
      window.removeEventListener('hashchange', hash);
    };
  }, []);
  function choose(f: Format | 'auto') {
    setPref(f);
    try {
      f === 'auto' ? localStorage.removeItem(key) : localStorage.setItem(key, f);
    } catch {
      /* restricted storage keeps in-memory preference */
    }
    const u = new URL(location.href);
    u.searchParams.delete('formato');
    const [h, q] = u.hash.split('?'),
      params = new URLSearchParams(q ?? '');
    params.delete('formato');
    if (f !== 'auto') params.set('formato', f);
    u.hash = h + (params.size ? '?' + params : '');
    history.replaceState(null, '', u);
  }
  return { format: (pref === 'auto' ? (portrait ? 'v' : 'h') : pref) as Format, pref, choose };
}
