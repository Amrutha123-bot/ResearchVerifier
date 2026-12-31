import { useState } from 'react';
import {
  AlertTriangle,
  BadgeCheck,
  CheckCircle2,
  ExternalLink,
  FileText,
  Globe,
  HelpCircle,
  Loader2,
  ThumbsDown,
  ThumbsUp,
} from 'lucide-react';
import type { Claim, Evidence, Verdict } from '@/services/types';
import { Badge, Button, Card, Skeleton } from './ui';
import { formatDateTime, formatVerdict, hostFromUrl } from '@/services/format';
import { cn } from '@/lib/utils';

const verdictMeta = {
  supported: {
    tone: 'success' as const,
    icon: CheckCircle2,
    ring: 'ring-emerald-200',
    bg: 'bg-emerald-50',
    text: 'text-emerald-700',
  },
  refuted: {
    tone: 'danger' as const,
    icon: AlertTriangle,
    ring: 'ring-rose-200',
    bg: 'bg-rose-50',
    text: 'text-rose-700',
  },
  not_enough_information: {
    tone: 'warning' as const,
    icon: HelpCircle,
    ring: 'ring-amber-200',
    bg: 'bg-amber-50',
    text: 'text-amber-700',
  },
} as const;

export function VerdictBanner({ verdict }: { verdict: Verdict }) {
  const meta = verdictMeta[verdict.label as keyof typeof verdictMeta] ?? verdictMeta.not_enough_information;
  const Icon = meta.icon;
  return (
    <div
      className={cn(
        'flex flex-col gap-4 rounded-xl p-6 ring-1 ring-inset sm:flex-row sm:items-center sm:justify-between',
        meta.bg,
        meta.ring,
      )}
    >
      <div className="flex items-start gap-4">
        <Icon className={cn('mt-0.5 h-7 w-7 shrink-0', meta.text)} aria-hidden />
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Verdict</p>
          <p className={cn('text-xl font-semibold tracking-tight', meta.text)}>{formatVerdict(verdict.label)}</p>
        </div>
      </div>
      <p className="text-xs text-slate-500 sm:text-right">
        Completed {formatDateTime(verdict.created_at)}
      </p>
    </div>
  );
}

export function SourceTypeIcon({ type, className }: { type: string; className?: string }) {
  return type === 'academic' ? (
    <FileText className={cn('h-4 w-4', className)} aria-hidden />
  ) : (
    <Globe className={cn('h-4 w-4', className)} aria-hidden />
  );
}

export function EvidenceCard({
  evidence,
  index,
}: {
  evidence: Evidence;
  index: number;
}) {
  const [expanded, setExpanded] = useState(false);
  const sourceUrl = evidence.source_url;

  const snippet = evidence.snippet
    .replace(/^#{1,6}\s+/gm, '')
    .replace(/\*\*(.*?)\*\*/g, '$1')
    .replace(/\*(.*?)\*/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\n{3,}/g, '\n\n')
    .trim();

  const isLong = snippet.length > 400;

  return (
    <Card className="animate-fade-up p-5">
      <div className="mb-3 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Badge tone="neutral">Evidence {index + 1}</Badge>
          <Badge tone={evidence.source_type === 'academic' ? 'info' : 'neutral'}>
            <SourceTypeIcon type={evidence.source_type} className="h-3 w-3" />
            {evidence.source_type === 'academic' ? 'Academic' : 'Web'}
          </Badge>
        </div>

        {sourceUrl && (
          <a
            href={sourceUrl}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 text-xs font-medium text-indigo-600 hover:text-indigo-500"
          >
            {hostFromUrl(sourceUrl)}
            <ExternalLink className="h-3 w-3" aria-hidden />
          </a>
        )}
      </div>

      <h3 className="text-sm font-semibold leading-snug text-slate-900">
        {evidence.title || (sourceUrl ? hostFromUrl(sourceUrl) : 'Source')}
      </h3>

      <p
        className={cn(
          'mt-2 whitespace-pre-line text-sm leading-relaxed text-slate-600',
          !expanded && 'line-clamp-4',
        )}
      >
        {snippet}
      </p>

      {isLong && (
        <button
          type="button"
          onClick={() => setExpanded((value) => !value)}
          className="mt-2 text-xs font-semibold text-indigo-600 hover:text-indigo-500"
        >
          {expanded ? 'Show less' : 'Show more'}
        </button>
      )}
    </Card>
  );
}

export function ContradictionList({ verdict }: { verdict: Verdict }) {
  if (!verdict.contradiction_flag) return null;

  return (
    <Card className="p-5">
      <div className="mb-3 flex items-center gap-2">
        <AlertTriangle className="h-4 w-4 text-amber-600" aria-hidden />
        <h3 className="text-sm font-semibold text-slate-900">
          Contradiction detected
        </h3>
      </div>

      <p className="rounded-lg bg-amber-50 px-4 py-3 text-sm text-amber-900">
        {verdict.contradiction_reason ||
          'Conflicting evidence was detected during verification.'}
      </p>
    </Card>
  );
}

export function ClaimHeader({ claim }: { claim: Claim }) {
  return (
    <div>
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Claim under review</p>
      <p className="mt-2 font-serif text-lg leading-relaxed text-slate-900">{claim.text}</p>
    </div>
  );
}

export function VerificationProgress() {
  const steps = ['Retrieving evidence', 'Reading sources', 'Cross-checking claims', 'Forming verdict'];
  return (
    <div className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-card">
      <div className="flex items-center gap-3">
        <Loader2 className="h-5 w-5 animate-spin text-indigo-600" aria-hidden />
        <p className="text-sm font-semibold text-slate-900">Verification in progress</p>
      </div>
      <ul className="space-y-3">
        {steps.map((step, i) => (
          <li key={step} className="flex items-center gap-3 text-sm text-slate-600">
            <BadgeCheck className="h-4 w-4 text-indigo-400" style={{ animationDelay: `${i * 0.4}s` }} aria-hidden />
            {step}
          </li>
        ))}
      </ul>
      <div className="space-y-2 pt-2">
        <Skeleton className="h-4 w-3/4" />
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-2/3" />
      </div>
    </div>
  );
}

export function FeedbackPanel({
  verdictId,
  onSubmitFeedback,
  submitted,
}: {
  verdictId: string;
  onSubmitFeedback: (rating: 'up' | 'down') => void;
  submitted: boolean;
}) {
  return (
    <Card className="p-5">
      <h3 className="text-sm font-semibold text-slate-900">Was this verdict helpful?</h3>
      <p className="mt-1 text-xs text-slate-500">
        Your feedback is stored against verdict <span className="font-mono">{verdictId.slice(0, 8)}</span>.
      </p>
      {submitted ? (
        <p className="mt-4 flex items-center gap-2 text-sm text-emerald-700">
          <ThumbsUp className="h-4 w-4" aria-hidden /> Thank you — feedback recorded.
        </p>
      ) : (
        <div className="mt-4 flex gap-2">
          <Button variant="secondary" onClick={() => onSubmitFeedback('up')} aria-label="Helpful">
            <ThumbsUp className="h-4 w-4" aria-hidden /> Helpful
          </Button>
          <Button variant="secondary" onClick={() => onSubmitFeedback('down')} aria-label="Not helpful">
            <ThumbsDown className="h-4 w-4" aria-hidden /> Not helpful
          </Button>
        </div>
      )}
    </Card>
  );
}
