import type { VerdictLabel } from './types';

export function formatVerdict(label: VerdictLabel | string): string {
  switch (label) {
    case 'supported':
      return 'Supported';
    case 'refuted':
      return 'Refuted';
    case 'not_enough_information':
      return 'Not Enough Information';
    default:
      return label;
  }
}

export function formatSourceTypes(sources: { source_type?: string }[] | string[]): string {
  const set = new Set<string>();
  for (const s of sources) {
    if (typeof s === 'string') set.add(s);
    else if (s?.source_type) set.add(s.source_type);
  }
  return [...set].join(' + ') || '—';
}

export function formatDateTime(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function hostFromUrl(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, '');
  } catch {
    return url;
  }
}

export function isValidClaim(text: string): boolean {
  return text.trim().length >= 12 && text.trim().length <= 600;
}
