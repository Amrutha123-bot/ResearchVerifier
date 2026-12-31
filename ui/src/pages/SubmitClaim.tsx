import { useState } from 'react';
import { Link, useLocation } from 'wouter';
import { ArrowRight, FileText, Globe, Info, Send } from 'lucide-react';
import { Badge, Button, Card } from '@/components/ui';
import { api } from '@/services/api';
import { errorMessage } from '@/services/hooks';
import { saveEntry } from '@/services/history';
import { isValidClaim } from '@/services/format';
import type { SourceType } from '@/services/types';
import { cn } from '@/lib/utils';

const sourceOptions: { value: SourceType; label: string; description: string; icon: typeof Globe }[] = [
  {
    value: 'web',
    label: 'Web',
    description: 'News, reference sites and general web pages',
    icon: Globe,
  },
  {
    value: 'academic',
    label: 'Academic',
    description: 'Peer-reviewed papers and pre-prints',
    icon: FileText,
  },
];

export default function SubmitClaim() {
  const [, navigate] = useLocation();
  const [text, setText] = useState('');
  const [sources, setSources] = useState<SourceType[]>(['web']);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [touched, setTouched] = useState(false);

  const valid = isValidClaim(text);
  const chars = text.trim().length;

  const toggleSource = (value: SourceType) =>
    setSources((prev) =>
      prev.includes(value) ? prev.filter((s) => s !== value) : [...prev, value],
    );


  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setTouched(true);

    if (!valid || sources.length === 0 || submitting) return;

    setSubmitting(true);
    setError(null);

    try {
      const submission = await api.createSubmission({
        input_type: 'text',
        input_text: text.trim(),
        selected_sources: sources,
      });

      const claimResponse = await api.addClaim(submission.id, [
        text.trim(),
      ]);

      const claim = claimResponse.claims[0];

      if (!claim) {
        throw new Error('The server did not return a created claim.');
      }

      saveEntry({
        submissionId: submission.id,
        claimId: claim.id,
        claimText: claim.text,
        sources,
        createdAt: new Date().toISOString(),
        origin: 'local',
        claimStatus: claim.status,
      });

      await api.verifySubmission(submission.id, [claim.id]);

      navigate(`/result/${submission.id}/${claim.id}`);
    } catch (err) {
      setError(errorMessage(err));
      setSubmitting(false);
    }
  }


  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <header className="animate-fade-up">
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Submit a claim</h1>
        <p className="mt-2 text-sm leading-relaxed text-slate-600">
          State a factual claim in a single sentence. The verifier will search your selected sources,
          weigh the evidence and return a verdict.
        </p>
      </header>

      <Card className="animate-fade-up p-6 sm:p-8">
        <form onSubmit={handleSubmit} className="space-y-8">
          <div>
            <label htmlFor="claim" className="block text-sm font-semibold text-slate-900">
              Claim
            </label>
            <textarea
              id="claim"
              value={text}
              onChange={(e) => setText(e.target.value)}
              onBlur={() => setTouched(true)}
              disabled={submitting}
              rows={5}
              placeholder="e.g. Drinking coffee before noon has no measurable effect on sleep quality."
              className={cn(
                'mt-3 w-full resize-none rounded-xl border bg-slate-50/50 px-4 py-3.5 font-serif text-base leading-relaxed text-slate-900',
                'placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/40 disabled:opacity-60',
                touched && !valid ? 'border-rose-300' : 'border-slate-200 focus:border-indigo-400',
              )}
            />
            <div className="mt-2 flex items-center justify-between text-xs">
              <p className={cn(touched && !valid ? 'text-rose-600' : 'text-slate-500')}>
                {chars === 0
                  ? 'A claim of at least 12 characters is required.'
                  : chars < 12
                    ? `${12 - chars} more characters needed.`
                    : chars > 600
                      ? 'Claims must be 600 characters or fewer.'
                      : 'Looks good.'}
              </p>
              <p className="text-slate-400">{chars}/600</p>
            </div>
          </div>

          <fieldset>
            <legend className="text-sm font-semibold text-slate-900">Evidence sources</legend>
            <p className="mt-1 text-xs text-slate-500">Choose at least one source to search.</p>
            <div className="mt-3 grid gap-3 sm:grid-cols-2">
              {sourceOptions.map((opt) => {
                const selected = sources.includes(opt.value);
                return (
                  <label
                    key={opt.value}
                    className={cn(
                      'flex cursor-pointer items-start gap-3 rounded-xl border p-4 transition-all',
                      selected
                        ? 'border-indigo-400 bg-indigo-50/60 ring-1 ring-indigo-300'
                        : 'border-slate-200 bg-white hover:border-slate-300',
                    )}
                  >
                    <input
                      type="checkbox"
                      checked={selected}
                      onChange={() => toggleSource(opt.value)}
                      className="mt-0.5 h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                    />
                    <span>
                      <span className="flex items-center gap-2 text-sm font-semibold text-slate-900">
                        <opt.icon className="h-4 w-4 text-slate-500" aria-hidden />
                        {opt.label}
                      </span>
                      <span className="mt-1 block text-xs text-slate-500">{opt.description}</span>
                    </span>
                  </label>
                );
              })}
            </div>
            {sources.length === 0 && touched && (
              <p className="mt-2 text-xs text-rose-600">Select at least one source.</p>
            )}
          </fieldset>

          {error && (
            <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
              {error}
            </div>
          )}

          <div className="flex flex-col gap-3 border-t border-slate-100 pt-6 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-2 text-xs text-slate-500">
              <Info className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden />
              <span>
                Verification usually takes under a minute. Keep this page open to watch the result.
              </span>
            </div>
            <Button type="submit" loading={submitting} disabled={!valid || sources.length === 0} className="px-6 sm:w-auto w-full">
              {!submitting && <Send className="h-4 w-4" aria-hidden />}
              {submitting ? 'Submitting…' : 'Verify claim'}
            </Button>
          </div>
        </form>
      </Card>

      <div className="flex items-center justify-center gap-2 text-xs text-slate-400">
        <Badge>Tip</Badge>
        <span>
          Claims work best when they are specific and checkable.{' '}
          <Link href="/history" className="text-indigo-600 hover:text-indigo-500">
            See past examples
          </Link>
          <ArrowRight className="inline h-3 w-3" aria-hidden />
        </span>
      </div>
    </div>
  );
}
