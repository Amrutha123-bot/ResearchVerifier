import { useCallback, useEffect, useState } from 'react';
import { api, ApiError } from './api';
import type { Claim, Submission } from './types';

function isApiError(error: unknown): error is InstanceType<typeof ApiError> {
  return error instanceof ApiError;
}

export function errorMessage(error: unknown): string {
  if (isApiError(error)) return error.message;
  if (error instanceof Error) return error.message;
  return 'Something went wrong. Please try again.';
}

export type ApiState = 'idle' | 'loading' | 'success' | 'error';

/**
 * Runs `fn` immediately and exposes its loading / error state.
 * Pass `false` as the second argument to defer the call until `start()`.
 */
export function useApi<T>(fn: () => Promise<T>, immediate = true) {
  const [state, setState] = useState<ApiState>(immediate ? 'loading' : 'idle');
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [token, setToken] = useState(0);

  useEffect(() => {
    if (!immediate && token === 0) return;
    let cancelled = false;
    setState('loading');
    setError(null);
    fn()
      .then((result) => {
        if (!cancelled) {
          setData(result);
          setState('success');
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(errorMessage(err));
          setState('error');
        }
      });
    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const start = useCallback(() => setToken((t) => t + 1), []);
  const refetch = start;

  return { state, data, error, refetch, start };
}

export function useSubmissionWithClaim(submissionId: string | null, claimId: string | null) {
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [claim, setClaim] = useState<Claim | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    if (!submissionId) return;
    let cancelled = false;
    setLoading(true);
    setError(null);
    (async () => {
      try {
        const sub = await api.getSubmission(submissionId);
        if (cancelled) return;
        setSubmission(sub);
        if (claimId) {
          const cl = await api.getClaim(claimId);
          if (!cancelled) setClaim(cl);
        }
        if (!cancelled) setLoading(false);
      } catch (err) {
        if (!cancelled) {
          setError(errorMessage(err));
          setLoading(false);
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [submissionId, claimId, tick]);

  const reload = useCallback(() => setTick((t) => t + 1), []);
  return { submission, claim, loading, error, reload };
}
