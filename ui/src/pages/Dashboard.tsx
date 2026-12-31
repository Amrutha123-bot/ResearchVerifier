import { useEffect, useState } from 'react';
import { Link } from 'wouter';
import {
  Activity,
  ArrowRight,
  CheckCircle2,
  Clock,
  FileText,
  Globe,
  History as HistoryIcon,
  PlusCircle,
  ShieldCheck,
  Upload,
  XCircle,
} from 'lucide-react';
import { Badge, Button, Card, ErrorNotice, Skeleton } from '@/components/ui';
import { api } from '@/services/api';
import { errorMessage } from '@/services/hooks';
import { loadHistory, type HistoryEntry } from '@/services/history';
import { formatDateTime, formatVerdict } from '@/services/format';
import type { HealthStatus } from '@/services/types';

const verdictBadge = {
  supported: { tone: 'success' as const, icon: CheckCircle2 },
  refuted: { tone: 'danger' as const, icon: XCircle },
  not_enough_information: { tone: 'warning' as const, icon: Clock },
};

export default function Dashboard() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [history, setHistory] = useState<HistoryEntry[]>([]);

  useEffect(() => {
    setHistory(loadHistory());
    api
      .health()
      .then(setHealth)
      .catch((err: unknown) => setHealthError(errorMessage(err)));
  }, []);

  const healthy = health?.status === 'ok';

  const stats = [
    { label: 'Total submissions', value: history.length, icon: FileText },
    {
      label: 'Supported',
      value: history.filter((h) => h.verdictLabel === 'supported').length,
      icon: CheckCircle2,
    },
    {
      label: 'Refuted',
      value: history.filter((h) => h.verdictLabel === 'refuted').length,
      icon: XCircle,
    },
    {
      label: 'In progress',
      value: history.filter((h) => h.claimStatus === 'processing' || h.claimStatus === 'pending').length,
      icon: Activity,
    },
  ];

  return (
    <div className="space-y-10">
      <section className="animate-fade-up">
        <div className="flex flex-col gap-6 rounded-2xl border border-slate-200/80 bg-white p-8 shadow-card sm:p-10">
          <div className="flex items-center gap-2">
            <Badge tone="info">
              <ShieldCheck className="h-3 w-3" aria-hidden /> AI claim verification
            </Badge>
          </div>
          <div>
            <h1 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
              Verify claims against real evidence.
            </h1>
            <p className="mt-3 max-w-2xl text-base leading-relaxed text-slate-600">
              Submit a factual claim and Research Verifier retrieves supporting and contradicting sources
              from the web and academic literature, then returns a clear verdict with the evidence behind it.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link href="/submit">
              <Button className="px-5">
                <PlusCircle className="h-4 w-4" aria-hidden /> New verification
              </Button>
            </Link>
            <Link href="/documents">
              <Button variant="secondary" className="px-5">
                <Upload className="h-4 w-4" aria-hidden /> Upload document
              </Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {stats.map((stat, i) => (
          <Card key={stat.label} className="animate-fade-up p-5" >
            <div className="flex items-center justify-between" style={{ animationDelay: `${i * 60}ms` }}>
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{stat.label}</p>
              <stat.icon className="h-4 w-4 text-slate-400" aria-hidden />
            </div>
            <p className="mt-2 text-2xl font-bold text-slate-900">{stat.value}</p>
          </Card>
        ))}
      </section>

      <section className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-slate-900">Recent activity</h2>
            <Link href="/history" className="text-sm font-medium text-indigo-600 hover:text-indigo-500">
              View all <span aria-hidden>→</span>
            </Link>
          </div>
          {history.length === 0 ? (
            <EmptyHistory />
          ) : (
            <ul className="space-y-3">
              {history.slice(0, 5).map((entry) => {
                const badge = entry.verdictLabel
                  ? verdictBadge[entry.verdictLabel as keyof typeof verdictBadge]
                  : null;
                return (
                  <li key={entry.submissionId}>
                    <Link href={`/result/${entry.submissionId}${entry.claimId ? `/${entry.claimId}` : ''}`}>
                      <Card className="group cursor-pointer p-4 hover:shadow-lift">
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
                            <Badge>
                              <Clock className="h-3 w-3" aria-hidden />
                              {entry.claimStatus ?? 'pending'}
                            </Badge>
                          )}
                          <span>{formatDateTime(entry.createdAt)}</span>
                          {entry.origin === 'local' && (
                            <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium text-slate-500">
                              stored locally
                            </span>
                          )}
                        </div>
                      </Card>
                    </Link>
                  </li>
                );
              })}
            </ul>
          )}
        </div>

        <div className="space-y-6">
          <Card className="p-5">
            <div className="mb-4 flex items-center gap-2">
              <Activity className="h-4 w-4 text-indigo-600" aria-hidden />
              <h2 className="text-sm font-semibold text-slate-900">System status</h2>
            </div>
            {healthError ? (
              <ErrorNotice message={healthError} />
            ) : health === null ? (
              <div className="space-y-2">
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-4 w-1/2" />
              </div>
            ) : (
              <ul className="space-y-3 text-sm">
                <li className="flex items-center justify-between">
                  <span className="text-slate-600">API service</span>
                  {healthy ? (
                    <Badge tone="success">
                      <CheckCircle2 className="h-3 w-3" aria-hidden /> Operational
                    </Badge>
                  ) : (
                    <Badge tone="danger">
                      <XCircle className="h-3 w-3" aria-hidden /> Degraded
                    </Badge>
                  )}
                </li>
                <li className="flex items-center justify-between">
                  <span className="text-slate-600">Reported status</span>
                  <span className="font-mono text-xs text-slate-800">{health.status}</span>
                </li>
              </ul>
            )}
          </Card>

          <Card className="p-5">
            <h2 className="text-sm font-semibold text-slate-900">Evidence sources</h2>
            <ul className="mt-4 space-y-3 text-sm text-slate-600">
              <li className="flex items-center gap-3">
                <Globe className="h-4 w-4 text-slate-400" aria-hidden />
                Live web sources for current facts
              </li>
              <li className="flex items-center gap-3">
                <FileText className="h-4 w-4 text-slate-400" aria-hidden />
                Academic literature and pre-prints
              </li>
            </ul>
            <Link href="/submit" className="mt-5 inline-flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-500">
              Run a verification <ArrowRight className="h-3.5 w-3.5" aria-hidden />
            </Link>
          </Card>
        </div>
      </section>
    </div>
  );
}

function EmptyHistory() {
  return (
    <div className="flex flex-col items-center rounded-xl border border-dashed border-slate-300 bg-white/60 px-6 py-12 text-center">
      <HistoryIcon className="mb-3 h-8 w-8 text-slate-300" aria-hidden />
      <p className="text-sm font-semibold text-slate-900">No verifications yet</p>
      <p className="mt-1 text-sm text-slate-500">Submit your first claim to see it here.</p>
      <Link href="/submit" className="mt-4">
        <Button variant="secondary">Submit a claim</Button>
      </Link>
    </div>
  );
}
