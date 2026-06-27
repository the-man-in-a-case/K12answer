// 管理后台 API 客户端（携带 JWT）
const TOKEN_KEY = 'gr_admin_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}
export function setToken(t: string) {
  localStorage.setItem(TOKEN_KEY, t)
}
export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}

async function http<T>(url: string, opts: RequestInit = {}): Promise<T> {
  const headers: Record<string, string> = { ...(opts.headers as any) }
  if (!(opts.body instanceof FormData)) headers['Content-Type'] = 'application/json'
  const tok = getToken()
  if (tok) headers['Authorization'] = `Bearer ${tok}`
  const res = await fetch(url, { ...opts, headers })
  if (res.status === 401) {
    clearToken()
    if (location.pathname !== '/login') location.href = '/login'
    throw new Error('未登录或登录过期')
  }
  if (!res.ok) {
    let detail = res.statusText
    try {
      detail = (await res.json()).detail || detail
    } catch {}
    throw new Error(detail)
  }
  if (res.status === 204) return undefined as T
  return res.json() as Promise<T>
}

export const api = {
  login: (username: string, password: string) =>
    http<{ access_token: string; username: string; role: string }>('/api/admin/login', {
      method: 'POST',
      body: JSON.stringify({ username, password })
    }),

  // 套卷
  listQuizSets: () => http<any[]>('/api/admin/quiz-sets'),
  getQuizSet: (id: number) => http<any>(`/api/admin/quiz-sets/${id}`),
  createQuizSet: (body: any) => http<any>('/api/admin/quiz-sets', { method: 'POST', body: JSON.stringify(body) }),
  updateQuizSet: (id: number, body: any) =>
    http<any>(`/api/admin/quiz-sets/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteQuizSet: (id: number) => http(`/api/admin/quiz-sets/${id}`, { method: 'DELETE' }),
  importQuizSet: (body: any) => http<any>('/api/admin/quiz-sets/import', { method: 'POST', body: JSON.stringify(body) }),

  // 题目
  addQuestion: (quizId: number, body: any) =>
    http<any>(`/api/admin/quiz-sets/${quizId}/questions`, { method: 'POST', body: JSON.stringify(body) }),
  updateQuestion: (qid: number, body: any) =>
    http<any>(`/api/admin/questions/${qid}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteQuestion: (qid: number) => http(`/api/admin/questions/${qid}`, { method: 'DELETE' }),

  // 知识库
  listKnowledge: () => http<any[]>('/api/admin/knowledge'),
  createKnowledge: (body: any) => http<any>('/api/admin/knowledge', { method: 'POST', body: JSON.stringify(body) }),
  updateKnowledge: (id: number, body: any) =>
    http<any>(`/api/admin/knowledge/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteKnowledge: (id: number) => http(`/api/admin/knowledge/${id}`, { method: 'DELETE' }),
  uploadKnowledge: (file: File, theme: string, title: string) => {
    const fd = new FormData()
    fd.append('file', file)
    return http<any>(
      `/api/admin/knowledge/upload?theme=${encodeURIComponent(theme)}&title=${encodeURIComponent(title)}`,
      { method: 'POST', body: fd }
    )
  },

  // 会话 / 看板
  listSessions: (params: Record<string, any> = {}) => {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== '' && v != null) as any
    ).toString()
    return http<{ total: number; items: any[] }>(`/api/admin/sessions?${qs}`)
  },
  getSession: (id: string) => http<any>(`/api/admin/sessions/${id}`),
  dashboard: () => http<any>('/api/admin/dashboard')
}
