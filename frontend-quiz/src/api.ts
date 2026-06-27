// C 端 API 客户端
const BASE = ''

async function http<T>(url: string, opts: RequestInit = {}): Promise<T> {
  const res = await fetch(BASE + url, {
    headers: { 'Content-Type': 'application/json', ...(opts.headers || {}) },
    ...opts
  })
  if (!res.ok) {
    let detail = res.statusText
    try {
      detail = (await res.json()).detail || detail
    } catch {}
    throw new Error(detail)
  }
  return res.json() as Promise<T>
}

export interface QuestionPublic {
  id: number
  order: number
  type: 'text_choice' | 'image_choice' | 'html_animation' | 'html_embed'
  title: string
  content: Record<string, any>
  options: Array<Record<string, any>>
}

export interface QuizPublic {
  id: number
  title: string
  theme: string
  description: string
  cover_image: string
  age_min: number
  age_max: number
  questions: QuestionPublic[]
}

export interface AnswerItem {
  question_id: number
  selected_keys?: string[]
  payload?: Record<string, any>
  dimension_scores?: Record<string, number>
}

export const api = {
  listPublished: () => http<QuizPublic[]>('/api/quiz/published'),
  getQuiz: (id: number) => http<QuizPublic>(`/api/quiz/${id}`),
  start: (body: { quiz_set_id: number; child_nickname: string; child_age: number; gender: string }) =>
    http<{ session_id: string }>('/api/session/start', { method: 'POST', body: JSON.stringify(body) }),
  submit: (sid: string, answers: AnswerItem[]) =>
    http<{ session_id: string; status: string }>(`/api/session/${sid}/submit`, {
      method: 'POST',
      body: JSON.stringify({ answers })
    }),
  status: (sid: string) =>
    http<{ session_id: string; status: string; error_message?: string }>(`/api/session/${sid}/status`),
  guide: (sid: string) =>
    http<{ session_id: string; status: string; qrcode_url: string; claim_hint: string }>(
      `/api/session/${sid}/guide`
    ),
  report: (token: string) => http<any>(`/api/session/report/${token}`)
}
