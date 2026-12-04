const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";
const AUTH_TOKEN_KEY = "hackerleap-code-admin-token";

export type Language = "java" | "python";

export type Tag = {
  id: number;
  name: string;
  slug: string;
};

export type QuestionListItem = {
  id: number;
  title: string;
  slug: string;
  difficulty: "easy" | "medium" | "hard";
  solved: boolean;
  revision_marked: boolean;
  test_case_count: number;
  tags: Tag[];
};

export type QuestionDetail = QuestionListItem & {
  description: string;
  starter_code: string;
  java_starter_code: string;
  python_starter_code: string;
  execution_mode: "stdin" | "function";
  function_name: string;
  has_reference_solution: boolean;
};

export type QuestionReferenceSolution = {
  id: number;
  title: string;
  slug: string;
  java_reference_solution: string;
  python_reference_solution: string;
};

export type TestCaseResult = {
  id: number;
  name: string;
  is_sample: boolean;
  is_hidden: boolean;
  status: SubmissionStatus;
  stdout: string;
  stderr: string;
  expected_output: string;
  execution_time_ms: number;
  memory_kb: number;
  custom_input: string;
};

export type SubmissionStatus = "pending" | "processing" | "accepted" | "wrong_answer" | "runtime_error" | "time_limit_exceeded";

export type Submission = {
  id: number;
  question: number;
  question_slug: string;
  question_title: string;
  submission_number: number | null;
  kind: "run" | "submit" | "custom";
  language: Language;
  code: string;
  status: SubmissionStatus;
  stdout: string;
  stderr: string;
  execution_time_ms: number;
  memory_kb: number;
  solve_time_seconds: number | null;
  marked_for_revision: boolean;
  passed_count: number;
  total_count: number;
  created_at: string;
  results: TestCaseResult[];
};

export type CustomTestCasePayload = {
  input: string;
  expected_output?: string;
};

export type SubmissionListItem = Omit<Submission, "code" | "stdout" | "stderr" | "results" | "question">;

export type RevisionSubmission = {
  id: number;
  question_slug: string;
  question_title: string;
  language: Language;
  code: string;
  execution_time_ms: number;
  memory_kb: number;
  created_at: string;
};

export type TrackQuestion = QuestionListItem & {
  track_order: number;
  is_required: boolean;
  recommended_time_minutes: number;
  pattern_note: string;
};

export type TrackSection = {
  id: number;
  title: string;
  description: string;
  order: number;
  questions: TrackQuestion[];
};

export type TrackDetail = {
  id: number;
  title: string;
  slug: string;
  description: string;
  sections: TrackSection[];
};

export type AuthUser = {
  id: number;
  username: string;
  email: string;
  is_staff: boolean;
  can_access_coding_platform: boolean;
};

export type AuthSession = {
  token: string;
  user: AuthUser;
};

export type ScratchpadDraft = {
  java_code: string;
  python_code: string;
  selected_language: Language;
  updated_at: string;
};

export type ScratchpadRunResult = {
  stdout: string;
  stderr: string;
  execution_time_ms: number;
  status: "completed" | "compile_error" | "runtime_error" | "time_limit_exceeded";
};

export type InterviewRoom = {
  id: string;
  title: string;
  problem_statement: string;
  language: Language;
  code: string;
  stdin: string;
  candidate_name: string;
  candidate_email: string;
  candidate_joined: boolean;
  interviewer_name: string;
  role: "interviewer" | "candidate" | "reviewer";
  is_closed: boolean;
  hr_share_emails?: string[];
  updated_at: string;
};

export type InterviewRunResult = ScratchpadRunResult;

let cachedAuthUser: AuthUser | null = null;
const authListeners = new Set<(user: AuthUser | null) => void>();

function notifyAuthListeners() {
  authListeners.forEach((listener) => listener(cachedAuthUser));
}

export function getCachedAuthUser() {
  return cachedAuthUser;
}

function setCachedAuthUser(user: AuthUser | null) {
  cachedAuthUser = user;
  notifyAuthListeners();
}

export function subscribeAuthSession(listener: (user: AuthUser | null) => void) {
  authListeners.add(listener);
  return () => authListeners.delete(listener);
}

export function getAuthToken() {
  if (typeof window === "undefined") {
    return null;
  }
  return window.localStorage.getItem(AUTH_TOKEN_KEY);
}

function setAuthToken(token: string) {
  window.localStorage.setItem(AUTH_TOKEN_KEY, token);
}

function clearAuthToken() {
  window.localStorage.removeItem(AUTH_TOKEN_KEY);
}

function clearAuthSession() {
  if (typeof window !== "undefined") {
    clearAuthToken();
  }
  setCachedAuthUser(null);
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getAuthToken();
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init?.headers ?? {}),
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    if (response.status === 401 || response.status === 403) {
      clearAuthSession();
    }
    throw new Error(detail.detail ?? `Request failed with ${response.status}`);
  }

  return response.json();
}

export async function loginAdmin(username: string, password: string) {
  const session = await request<AuthSession>("/auth/login/", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
  setAuthToken(session.token);
  setCachedAuthUser(session.user);
  return session;
}

export async function getCurrentAdmin() {
  const user = await request<AuthUser>("/auth/me/");
  setCachedAuthUser(user);
  return user;
}

export async function logoutAdmin() {
  try {
    await request<{ status: string }>("/auth/logout/", { method: "POST", body: "{}" });
  } finally {
    clearAuthSession();
  }
}

export function getQuestions() {
  return request<QuestionListItem[]>("/questions/");
}

export function getScratchpadDraft() {
  return request<ScratchpadDraft>("/scratchpad/");
}

export function saveScratchpadDraft(draft: Pick<ScratchpadDraft, "java_code" | "python_code" | "selected_language">) {
  return request<ScratchpadDraft>("/scratchpad/", { method: "PUT", body: JSON.stringify(draft) });
}

export function runScratchpad(language: Language, code: string, input: string) {
  return request<ScratchpadRunResult>("/scratchpad/run/", { method: "POST", body: JSON.stringify({ language, code, input }) });
}

export function createInterviewRoom(payload: Pick<InterviewRoom, "title" | "problem_statement" | "language">) {
  return request<InterviewRoom>("/interview-rooms/", { method: "POST", body: JSON.stringify(payload) });
}

export function getInterviewRoom(id: string) {
  return request<InterviewRoom>(`/interview-rooms/${id}/`);
}

export function updateInterviewRoom(id: string, payload: Partial<Pick<InterviewRoom, "title" | "problem_statement" | "language" | "code" | "stdin" | "candidate_name" | "candidate_email">>) {
  return request<InterviewRoom>(`/interview-rooms/${id}/`, { method: "PATCH", body: JSON.stringify(payload) });
}

export function closeInterviewRoom(id: string) {
  return request<InterviewRoom>(`/interview-rooms/${id}/close/`, { method: "POST", body: "{}" });
}

export function shareInterviewRoom(id: string, email: string) {
  return request<InterviewRoom>(`/interview-rooms/${id}/share/`, { method: "POST", body: JSON.stringify({ email }) });
}

export function runInterviewRoom(id: string) {
  return request<InterviewRunResult>(`/interview-rooms/${id}/run/`, { method: "POST", body: "{}" });
}

export function getTrack(slug: string) {
  return request<TrackDetail>(`/tracks/${slug}/`);
}

export function getQuestion(slug: string) {
  return request<QuestionDetail>(`/questions/${slug}/`);
}

export function getQuestionReferenceSolution(slug: string) {
  return request<QuestionReferenceSolution>(`/questions/${slug}/reference-solution/`);
}

export function markQuestionForRevision(slug: string, marked: boolean) {
  return request<{ revision_marked: boolean; submission: SubmissionListItem | null }>(`/questions/${slug}/revision/`, {
    method: "POST",
    body: JSON.stringify({ marked }),
  });
}

export function runCode(slug: string, code: string, language: Language) {
  return request<Submission>(`/questions/${slug}/run/`, {
    method: "POST",
    body: JSON.stringify({ code, language }),
  });
}

export function runCustomCode(slug: string, code: string, language: Language, testCases: CustomTestCasePayload[]) {
  return request<Submission>(`/questions/${slug}/custom-run/`, {
    method: "POST",
    body: JSON.stringify({ code, language, test_cases: testCases }),
  });
}

export function submitCode(slug: string, code: string, language: Language, solveTimeSeconds?: number | null) {
  return request<Submission>(`/questions/${slug}/submit/`, {
    method: "POST",
    body: JSON.stringify({ code, language, solve_time_seconds: solveTimeSeconds ?? null }),
  });
}

export function getSubmissions(slug: string) {
  return request<SubmissionListItem[]>(`/questions/${slug}/submissions/`);
}

export function getRevisionSubmissions() {
  return request<RevisionSubmission[]>("/revision/");
}

export function getTrackRevisionSubmissions(trackSlug: string) {
  return request<RevisionSubmission[]>(`/tracks/${trackSlug}/revision/`);
}

export function getSubmission(id: string) {
  return request<Submission>(`/submissions/${id}/`);
}
