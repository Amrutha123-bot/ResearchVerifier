
export type InputType = 'text' | 'pdf';

export type SourceType = 'document' | 'web' | 'academic';

export type SubmissionStatus =
  | 'queued'
  | 'extracting'
  | 'review_required'
  | 'verifying'
  | 'completed'
  | 'partial'
  | 'failed';

export type ClaimStatus =
  | 'draft'
  | 'approved'
  | 'queued'
  | 'running'
  | 'done'
  | 'failed'
  | 'excluded';

export type VerdictLabel =
  | 'supported'
  | 'refuted'
  | 'not_enough_info';

export type EvidenceClassification =
  | 'supports'
  | 'refutes'
  | 'neutral'
  | 'unclassified';

export type ContentType = 'full_text' | 'abstract' | 'metadata_only';

export interface SubmissionCreate {
  input_type: InputType;
  input_text?: string;
  document_id?: string;
  selected_sources?: SourceType[];
}

export interface Submission {
  id: string;
  input_type: InputType;
  input_text: string | null;
  document_id: string | null;
  status: SubmissionStatus;
  selected_sources: string[] | null;
  created_at: string;
  updated_at: string;
  claims?: ClaimRead[];
}

export interface SubmissionDetail extends Submission {
  claims: ClaimRead[];
}

export interface ClaimCreate {
  texts: string[];
}

export interface ClaimVerify {
  claim_ids: string[];
}

export interface ClaimVerifyResponse {
  submission_id: string;
  approved_claims: string[];
  message: string;
}

export interface ClaimRead {
  id: string;
  submission_id: string;
  text: string;
  status: ClaimStatus;
  created_at: string;
  updated_at: string;
}

export interface Evidence {
  id: string;
  verdict_id: string;
  source_type: SourceType;
  content_type: ContentType;
  classification: EvidenceClassification;
  title: string | null;
  source_url: string | null;
  source_ref: string | null;
  snippet: string;
  publication_date: string | null;
  citation_count: number | null;
  relevance_score: number | null;
  retrieved_at: string;
}

export interface Verdict {
  id: string;
  claim_id: string;
  label: VerdictLabel;
  explanation: string;
  confidence: number | null;
  contradiction_flag: boolean;
  contradiction_reason: string | null;
  created_at: string;
}

export interface ClaimDetail extends ClaimRead {
  verdict: Verdict | null;
  evidence: Evidence[];
}

// Compatibility type for existing UI components.
// The API's GET /claims/{id} returns these detail fields.
export interface Claim extends ClaimRead {
  verdict?: Verdict | null;
  evidence?: Evidence[];
}

export interface ClaimCreatedResponse {
  submission_id: string;
  status: SubmissionStatus;
  claims: ClaimRead[];
  total_claims: number;
}

export interface FeedbackCreate {
  rating: number;
  comment?: string;
}

export interface FeedbackRead {
  id: string;
  verdict_id: string;
  rating: number;
  comment: string | null;
  created_at: string;
}

export interface HealthStatus {
  status: string;
  [key: string]: unknown;
}

export interface DocumentUploadResult {
  document_id: string;
  filename: string;
  size_bytes: number;
  status: string;
  message: string;
}
