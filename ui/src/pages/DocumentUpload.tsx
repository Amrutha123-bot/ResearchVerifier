import { useRef, useState } from 'react';
import { CheckCircle2, FileText, Info, UploadCloud } from 'lucide-react';
import { Badge, Button, Card } from '@/components/ui';
import { api } from '@/services/api';
import { errorMessage } from '@/services/hooks';
import { cn } from '@/lib/utils';

type Phase = 'idle' | 'uploading' | 'ingesting' | 'done' | 'error';

export default function DocumentUpload() {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [phase, setPhase] = useState<Phase>('idle');
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<{ id: string; filename: string; status: string } | null>(null);
  const [dragging, setDragging] = useState(false);

  const pickFile = (f: File | undefined | null) => {
    if (!f) return;
    if (!f.name.toLowerCase().endsWith('.pdf')) {
      setError('Only PDF files are supported.');
      return;
    }
    if (f.size > 25 * 1024 * 1024) {
      setError('Files must be 25 MB or smaller.');
      return;
    }
    setFile(f);
    setError(null);
    setResult(null);
    setPhase('idle');
    setProgress(0);
  };

  async function handleUpload() {
    if (!file) return;
    setPhase('uploading');
    setError(null);
    setProgress(15);

    // Simulated progress while the request is in flight (fetch has no upload events).
    const tick = setInterval(() => setProgress((p) => Math.min(p + 7, 90)), 250);
    try {
      const doc = await api.uploadDocument(file);
      clearInterval(tick);
      setProgress(100);
      setResult({ id: doc.document_id, filename: doc.filename, status: doc.status });
      setPhase('ingesting');
      setTimeout(() => setPhase('done'), 1200);
    } catch (err) {
      clearInterval(tick);
      setError(errorMessage(err));
      setPhase('error');
    }
  }

  const busy = phase === 'uploading' || phase === 'ingesting';

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <header className="animate-fade-up">
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Upload a document</h1>
        <p className="mt-2 text-sm leading-relaxed text-slate-600">
          Add PDFs — papers, reports, whitepapers — to enrich the knowledge available to the verifier.
        </p>
      </header>

      <Card className="animate-fade-up p-6 sm:p-8">
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            pickFile(e.dataTransfer.files?.[0]);
          }}
          className={cn(
            'flex flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-12 text-center transition-colors',
            dragging ? 'border-indigo-400 bg-indigo-50/60' : 'border-slate-300 bg-slate-50/50',
          )}
        >
          <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-white shadow-card">
            <UploadCloud className="h-6 w-6 text-indigo-600" aria-hidden />
          </div>
          <p className="text-sm font-semibold text-slate-900">Drag and drop your PDF here</p>
          <p className="mt-1 text-xs text-slate-500">PDF only, up to 25 MB</p>
          <input
            ref={inputRef}
            type="file"
            accept="application/pdf"
            className="hidden"
            onChange={(e) => pickFile(e.target.files?.[0])}
          />
          <Button
            variant="secondary"
            className="mt-5"
            onClick={() => inputRef.current?.click()}
            disabled={busy}
          >
            Browse files
          </Button>
          {file && (
            <div className="mt-6 flex items-center gap-3 rounded-lg border border-slate-200 bg-white px-4 py-3 text-left shadow-sm">
              <FileText className="h-5 w-5 shrink-0 text-indigo-500" aria-hidden />
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-slate-900">{file.name}</p>
                <p className="text-xs text-slate-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
              </div>
            </div>
          )}
        </div>

        {error && (
          <div role="alert" className="mt-5 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
            {error}
          </div>
        )}

        {busy && (
          <div className="mt-6">
            <div className="mb-2 flex items-center justify-between text-xs text-slate-600">
              <span>{phase === 'uploading' ? 'Uploading…' : 'Ingesting document…'}</span>
              <span>{progress}%</span>
            </div>
            <div className="h-2 overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-indigo-600 transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        {phase === 'done' && result && (
          <div className="mt-6 flex items-start gap-3 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3">
            <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" aria-hidden />
            <div className="text-sm">
              <p className="font-medium text-emerald-800">Upload received</p>
              <p className="mt-0.5 text-emerald-700">
                {result.filename} was accepted and is being ingested (status: {result.status}).
              </p>
            </div>
          </div>
        )}

        <div className="mt-8 flex justify-end">
          <Button onClick={handleUpload} loading={busy} disabled={!file || phase === 'done'}>
            <UploadCloud className="h-4 w-4" aria-hidden />
            {busy ? 'Working…' : 'Upload document'}
          </Button>
        </div>
      </Card>

      <Card className="border-indigo-100 bg-indigo-50/40 p-5">
        <div className="flex items-start gap-3">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-indigo-500" aria-hidden />
          <div className="text-sm text-slate-700">
            <p className="font-semibold text-slate-900">Two separate steps</p>
            <p className="mt-1 leading-relaxed">
              Uploading a document only starts <span className="font-medium">ingestion</span> — extracting
              and indexing its content. It does not automatically verify any claims. To check facts,
              submit a claim on the{' '}
              <a href="/submit" className="font-medium text-indigo-600 hover:text-indigo-500">
                Submit Claim
              </a>{' '}
              page; ingested documents may then be used as evidence.
            </p>
          </div>
        </div>
      </Card>

      <div className="flex justify-center">
        <Badge>Step 1 of 2 — ingestion</Badge>
      </div>
    </div>
  );
}
