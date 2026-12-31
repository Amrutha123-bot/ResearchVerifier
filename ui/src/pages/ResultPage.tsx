import { useCallback, useEffect, useRef, useState } from 'react';
import { Link, useLocation, useParams } from 'wouter';
import { ArrowLeft, RefreshCw } from 'lucide-react';
import { Badge, Button, Card, ErrorNotice } from '@/components/ui';
import {
  ClaimHeader,
  ContradictionList,
  EvidenceCard,
  FeedbackPanel,
  VerdictBanner,
  VerificationProgress,
} from '@/components/Verification';
import { api } from '@/services/api';
import { errorMessage } from '@/services/hooks';
import { updateEntry } from '@/services/history';
import type { Claim } from '@/services/types';
const POLL_MS = 4000;
const TERMINAL = new Set(['done', 'failed', 'excluded']);

export default function ResultPage() {
  const params = useParams<{ submissionId: string; claimId?: string }>();
  const [, navigate] = useLocation();
  const submissionId = params?.submissionId ?? '';
  const claimId = params?.claimId ?? null;

  const [claim, setClaim] = useState<Claim | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const fetchClaim = useCallback(async () => {
    try {
      const data = await api.getClaim(claimId ?? submissionId);
      setClaim(data);
      setError(null);
      return data;
    } catch (err) {
      setError(errorMessage(err));
      return null;
    } finally {
      setLoading(false);
    }
  }, [claimId, submissionId]);

  useEffect(() => {
    let cancelled = false;

    const scheduleNextPoll = () => {
      if (cancelled) return;

      timer.current = setTimeout(async () => {
        if (cancelled) return;

        const next = await fetchClaim();

        if (
          !cancelled &&
          (!next || !TERMINAL.has(next.status))
        ) {
          scheduleNextPoll();
        }
      }, POLL_MS);
    };

    setLoading(true);

    fetchClaim().then((data) => {
      if (
        !cancelled &&
        (!data || !TERMINAL.has(data.status))
      ) {
        scheduleNextPoll();
      }
    });

    return () => {
      cancelled = true;

      if (timer.current) {
        clearTimeout(timer.current);
        timer.current = null;
      }
    };
  }, [fetchClaim]);

  useEffect(() => {
    if (claim) {
      updateEntry(claim.submission_id ?? submissionId, {
        claimStatus: claim.status,
        verdictLabel: claim.verdict?.label ?? null,
        origin: 'server',
      });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [claim?.status, claim?.verdict?.label]);

  const handleFeedback = async (rating: 'up' | 'down') => {
    if (!claim?.verdict) return;

    try {
      await api.submitFeedback(claim.verdict.id, {
        rating: rating === 'up' ? 5 : 1,
      });
      setFeedbackSubmitted(true);
    } catch (err) {
      setError(errorMessage(err));
    }
  };

  if (loading && !claim) {
    return (
      <div className="space-y-6">
        <div className="skeleton h-24 w-full rounded-xl" />
        <div className="skeleton h-40 w-full rounded-xl" />
        <div className="skeleton h-64 w-full rounded-xl" />
      </div>
    );
  }

  if (error && !claim) {
    return (
      <div className="space-y-6">
        <Button variant="ghost" onClick={() => navigate('/history')}>
          <ArrowLeft className="h-4 w-4" aria-hidden /> Back to history
        </Button>
        <ErrorNotice message={error} onRetry={fetchClaim} />
      </div>
    );
  }

  if (!claim) return null;

  const verdict = claim.verdict;
  const evidence = claim.evidence ?? [];
  const stillRunning = !TERMINAL.has(claim.status);
  const failed = claim.status === 'failed';

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="flex items-center justify-between">
        <Button variant="ghost" onClick={() => navigate('/history')}>
          <ArrowLeft className="h-4 w-4" aria-hidden /> History
        </Button>
        <Button variant="secondary" onClick={fetchClaim} loading={loading}>
          <RefreshCw className="h-4 w-4" aria-hidden /> Refresh
        </Button>
      </div>

      {error && <ErrorNotice message={error} onRetry={fetchClaim} />}

      <Card className="animate-fade-up p-6 sm:p-8">
        <ClaimHeader claim={claim} />
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <Badge tone={stillRunning ? 'info' : failed ? 'danger' : 'success'}>
            {claim.status}
          </Badge>
          {stillRunning && <span className="text-xs text-slate-500">Polling every {POLL_MS / 1000}s…</span>}
        </div>
      </Card>

      {stillRunning && <VerificationProgress />}

      {failed && (
        <ErrorNotice
          message="Verification failed for this claim. The service may be temporarily unavailable — try resubmitting the claim."
        />
      )}

      {verdict && (
        <>
          <div className="animate-fade-up">
            <VerdictBanner verdict={verdict} />
          </div>

          <Card className="animate-fade-up p-6 sm:p-8">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Explanation</h2>
            <p className="mt-3 font-serif text-base leading-relaxed text-slate-800">
              {verdict.explanation}
            </p>
          </Card>

          {evidence.length > 0 && (
            <section className="space-y-4">
              <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
                Evidence ({evidence.length})
              </h2>
              <div className="grid gap-4 sm:grid-cols-2">
                {evidence.map((item, index) => (
                  <EvidenceCard key={item.id} evidence={item} index={index} />
                ))}
              </div>
            </section>
          )}

          {evidence.length === 0 && (
            <Card className="p-6 text-sm text-slate-500">
              No evidence snippets were returned for this verdict.
            </Card>
          )}

          <ContradictionList verdict={verdict} />

          {verdict.id && (
            <FeedbackPanel
              verdictId={verdict.id}
              onSubmitFeedback={handleFeedback}
              submitted={feedbackSubmitted}
            />
          )}
        </>
      )}

      {!verdict && !stillRunning && !failed && (
        <Card className="p-6 text-sm text-slate-500">
          Verification finished but no verdict was attached to this claim yet.{' '}
          <Link href="/history" className="text-indigo-600 hover:text-indigo-500">
            Return to history
          </Link>
        </Card>
      )}
    </div>
  );
}
