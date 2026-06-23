const API_URL = import.meta.env.VITE_API_URL ?? ''

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message)
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string | null,
): Promise<T> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> | undefined),
  }
  if (token) headers.Authorization = `Bearer ${token}`

  const res = await fetch(`${API_URL}${path}`, { ...options, headers })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new ApiError(data.detail ?? data.error ?? 'Request failed', res.status)
  }
  return data as T
}

export interface User {
  id: string
  email: string
  display_name: string | null
  is_active: boolean
  created_at: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  expires_in: number
}

export interface BotStatus {
  running: boolean
  state: string
  message: string
  ai_available: boolean
  cloud_ready: boolean
}

export interface SetupStatus {
  is_first_run: boolean
  ai_available: boolean
  bot_worker_configured: boolean
}

export const api = {
  register: (body: { email: string; password: string; display_name?: string; invite_code?: string }) =>
    request<TokenResponse>('/api/auth/register', { method: 'POST', body: JSON.stringify(body) }),

  login: (body: { email: string; password: string }) =>
    request<TokenResponse>('/api/auth/login', { method: 'POST', body: JSON.stringify(body) }),

  me: (token: string) => request<User>('/api/auth/me', {}, token),

  botStatus: (token: string) => request<BotStatus>('/api/bot/status', {}, token),

  botStart: (token: string) => request<BotStatus>('/api/bot/start', { method: 'POST' }, token),

  botStop: (token: string) => request<BotStatus>('/api/bot/stop', { method: 'POST' }, token),

  setupStatus: (token: string) => request<SetupStatus>('/api/setup/status', {}, token),
}
