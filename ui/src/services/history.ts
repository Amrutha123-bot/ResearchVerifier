import type { SourceType, VerdictLabel } from './types';

export interface HistoryEntry {
  submissionId: string;
  claimId: string | null;
  claimText: string;
  sources: SourceType[];
  createdAt: string;
  /** server means it was fetched from the API; local means it was stored in this browser only */
  origin: 'server' | 'local';
  verdictLabel?: VerdictLabel | null;
  claimStatus?: string | null;
}

const KEY = 'research-verifier/history/v1';
const MAX_ENTRIES = 50;

export function loadHistory(): HistoryEntry[] {
  try {
    const raw = window.localStorage.getItem(KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as HistoryEntry[];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function persist(entries: HistoryEntry[]) {
  try {
    window.localStorage.setItem(KEY, JSON.stringify(entries.slice(0, MAX_ENTRIES)));
  } catch {
    // storage full or unavailable — history is best-effort
  }
}

export function saveEntry(entry: HistoryEntry): HistoryEntry[] {
  const next = [entry, ...loadHistory().filter((e) => e.submissionId !== entry.submissionId)];
  persist(next);
  return next;
}

export function updateEntry(submissionId: string, patch: Partial<HistoryEntry>): HistoryEntry[] {
  const next = loadHistory().map((e) => (e.submissionId === submissionId ? { ...e, ...patch } : e));
  persist(next);
  return next;
}

export function clearHistory(): void {
  try {
    window.localStorage.removeItem(KEY);
  } catch {
    // ignore
  }
}
