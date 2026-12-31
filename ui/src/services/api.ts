
import type {
  ClaimCreatedResponse,
  ClaimDetail,
  ClaimVerifyResponse,
  DocumentUploadResult,
  FeedbackCreate,
  FeedbackRead,
  HealthStatus,
  Submission,
  SubmissionCreate,
  SubmissionDetail,
} from './types';

const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'
).replace(/\/+$/, '');

export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;

  try {
    response = await fetch(`${BASE_URL}${path}`, {
      headers:
        init?.body instanceof FormData
          ? init?.headers
          : { 'Content-Type': 'application/json', ...init?.headers },
      ...init,
    });
  } catch {
    throw new ApiError(
      'Could not reach the verification service. Check that the API is running and the base URL is configured.',
      0,
    );
  }

  if (!response.ok) {
    const detail = await response
      .json()
      .then((body: { detail?: unknown }) =>
        typeof body?.detail === 'string'
          ? body.detail
          : JSON.stringify(body?.detail ?? body),
      )
      .catch(() => response.statusText);

    throw new ApiError(
      detail || 'The request failed unexpectedly.',
      response.status,
    );
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export const api = {
  health: () => request<HealthStatus>('/health'),

  createSubmission: (payload: SubmissionCreate) =>
    request<Submission>('/submissions', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  getSubmission: (submissionId: string) =>
    request<SubmissionDetail>(`/submissions/${submissionId}`),

  addClaim: (submissionId: string, texts: string[]) =>
    request<ClaimCreatedResponse>(`/submissions/${submissionId}/claims`, {
      method: 'POST',
      body: JSON.stringify({ texts }),
    }),

  verifySubmission: (submissionId: string, claimIds: string[]) =>
    request<ClaimVerifyResponse>(`/submissions/${submissionId}/verify`, {
      method: 'POST',
      body: JSON.stringify({ claim_ids: claimIds }),
    }),

  getClaim: (claimId: string) =>
    request<ClaimDetail>(`/claims/${claimId}`),

  uploadDocument: (file: File) => {
    const form = new FormData();
    form.append('file', file);

    return request<DocumentUploadResult>('/documents/', {
      method: 'POST',
      body: form,
    });
  },

  submitFeedback: (verdictId: string, payload: FeedbackCreate) =>
    request<FeedbackRead>(`/verdicts/${verdictId}/feedback`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
};
