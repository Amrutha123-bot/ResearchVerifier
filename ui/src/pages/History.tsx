import { useEffect, useState } from 'react';
import { Link } from 'wouter';
import { ArrowRight, CheckCircle2, Clock, HardDrive, Server, Trash2, XCircle } from 'lucide-react';
import { Badge, Button, Card, EmptyState } from '@/components/ui';
import { clearHistory, loadHistory, type HistoryEntry } from '@/services/history';
import { formatDateTime, formatVerdict } from '@/services/format';

const verdictBadge = {
  supported: { tone: 'success' as const, icon: CheckCircle2 },
  refuted: { tone: 'danger' as const, icon: XCircle },
  not_enough_information: { tone: 'warning' as const, icon: Clock },
} as const;

export default function History() {
  const [entries, setEntries] = useState<HistoryEntry[] | null>(null);

  useEffect(() => {
    setEntries(loadHistory());
  }, []);

  const handleClear = () => {
    clearHistory();
    setEntries([]);
  };

  if (entries === null) {
    return (
      <div className="space-y-4">
        <div className="skeleton h-10 w-64" />
        <div className="skeleton h-20 w-full rounded-xl" />
        <div className="skeleton h-20 w-full rounded-xl" />
      </div>
    );
  }

  const serverEntries = entries.filter((e) => e.origin === 'server');
  const localEntries = entries.filter((e) => e.origin !== 'server');

  return (
    <div className="space-y-8">
      <header className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between animate-fade-up">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">History</h1>
          <p className="mt-1 text-sm text-slate-600">
            Your recent submissions. This browser keeps its own record; the backend does not yet expose
            a history listing.
          </p>
        </div>
        {entries.length > 0 && (
          <Button variant="secondary" onClick={handleClear} className="text-rose-600">
            <Trash2 className="h-4 w-4" aria-hidden /> Clear local history
          </Button>
        )}
      </header>

      {entries.length === 0 && (
        <EmptyState
          icon={Clock}
          title="No submissions yet"
          description="Verified claims will appear here after you submit them."
        />
      )}

      {localEntries.length > 0 && (
        <Section
          title="Recent submissions"
          icon={HardDrive}
          note="Stored locally in this browser"
          entries={localEntries}
        />
      )}

      {serverEntries.length > 0 && (
        <Section
          title="Server-side history"
          icon={Server}
          note="Fetched from the API"
          entries={serverEntries}
        />
      )}
    </div>
  );
}

function Section({
  title,
  note,
  icon: Icon,
  entries,
}: {
  title: string;
  note: string;
  icon: typeof HardDrive;
  entries: HistoryEntry[];
}) {
  return (
    <section>
      <div className="mb-3 flex items-center gap-2">
        <Icon className="h-4 w-4 text-slate-400" aria-hidden />
        <h2 className="text-sm font-semibold text-slate-900">{title}</h2>
        <span className="text-xs text-slate-400">{note}</span>
      </div>
      <ul className="space-y-3">
        {entries.map((entry) => {
          const badge = entry.verdictLabel
            ? verdictBadge[entry.verdictLabel as keyof typeof verdictBadge]
            : null;
          return (
            <li key={entry.submissionId + (entry.claimId ?? '')} className="animate-fade-up">
              {entry.claimId ? (
                <Link href={`/result/${entry.submissionId}/${entry.claimId}`}>
                  <Card className="group cursor-pointer p-5 hover:shadow-lift">
                  <div className="flex items-start justify-between gap-4">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-slate-900 group-hover:text-indigo-700">
                        {entry.claimText || 'Untitled submission'}
                      </p>
                      <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                        {badge ? (
                          <Badge tone={badge.tone}>
                            <badge.icon className="h-3 w-3" aria-hidden />
                            {formatVerdict(entry.verdictLabel!)}
                          </Badge>
                        ) : (
                          <Badge tone="info">
                            <Clock className="h-3 w-3" aria-hidden />
                            {entry.claimStatus ?? 'pending'}
                          </Badge>
                        )}
                        <span>{formatDateTime(entry.createdAt)}</span>
                        {entry.sources.length > 0 && (
                          <Badge>{entry.sources.join(' + ')}</Badge>
                        )}
                        {entry.origin === 'local' && (
                          <Badge>
                            <HardDrive className="h-3 w-3" aria-hidden /> local
                          </Badge>
                        )}
                      </div>
                    </div>
                    <ArrowRight
                      className="mt-1 h-4 w-4 shrink-0 text-slate-300 transition-transform group-hover:translate-x-0.5 group-hover:text-indigo-500"
                      aria-hidden
                    />
                  </div>
                  </Card>
                </Link>
              ) : (
                <Card className="p-5">
                  <p className="text-sm text-slate-500">No claim result is available for this entry.</p>
                </Card>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
