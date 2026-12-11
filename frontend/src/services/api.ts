import type { SimulationResult } from '../types'

const BASE = import.meta.env.VITE_API_URL || ''

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
  })
  if (!response.ok) {
    const detail = await response.text()
    throw new Error(`${response.status}: ${detail.slice(0, 300)}`)
  }
  return response.json() as Promise<T>
}

export const api = {
  overview: () => request<any>('/api/visualization/overview'),
  systemStatus: () => request<any>('/api/system/status'),
  templates: () => request<any[]>('/api/prompt-templates'),
  tools: () => request<any[]>('/api/tools'),
  experiments: () => request<{ total: number; experiments: any[] }>('/api/experiments'),
  result: (id: string) => request<SimulationResult>(`/api/results/${id}`),
  job: (id: string) => request<any>(`/api/simulations/${id}`),
  checkpoint: (id: string) => request<any>(`/api/simulations/${id}/checkpoint`),
  approve: (id: string, approve: boolean) =>
    request<{ simulation_id: string; approved: boolean }>(`/api/simulations/${id}/approve?approve=${approve}`, {
      method: 'POST',
    }),
  run: (payload: Record<string, any>) =>
    request<{ simulation_id: string; status: string; cached?: boolean; result?: SimulationResult }>('/api/simulations', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  runDemo: () =>
    request<{ simulation_id: string; status: string; cached?: boolean; cached_at?: string; result?: SimulationResult }>('/api/demo/run', { method: 'POST' }),
  clearDemoCache: () => request<{ cleared: boolean }>('/api/demo/cache', { method: 'DELETE' }),
  runDesignDemo: () =>
    request<{ simulation_id: string; status: string; cached?: boolean; cached_at?: string; result?: SimulationResult }>('/api/design-demo/run', { method: 'POST' }),
  clearDesignDemoCache: () => request<{ cleared: boolean }>('/api/design-demo/cache', { method: 'DELETE' }),
  fieldQuery: (payload: Record<string, any>) =>
    request<any>('/api/field/query', { method: 'POST', body: JSON.stringify(payload) }),
}
