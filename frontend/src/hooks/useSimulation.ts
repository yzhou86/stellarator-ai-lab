import { useCallback, useEffect, useState } from 'react'
import { api } from '../services/api'
import type { SimulationResult } from '../types'

export function useLatestResult() {
  const [result, setResult] = useState<SimulationResult | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const refresh = useCallback(async () => {
    setLoading(true)
    try {
      const data = await api.experiments()
      if (data.experiments.length) {
        setResult(await api.result(data.experiments[0].simulation_id))
      } else {
        setResult(null)
      }
      setError('')
    } catch (e: any) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { refresh() }, [refresh])
  return { result, loading, error, refresh }
}

export function useJobPolling(id: string | null, onDone?: (result: SimulationResult) => void) {
  const [job, setJob] = useState<any>(null)
  useEffect(() => {
    if (!id) return
    let active = true
    let timer: number | undefined
    const poll = async () => {
      try {
        const data = await api.job(id)
        if (!active) return
        setJob(data)
        if (data.status === 'completed' || data.status === 'failed') {
          onDone?.(data.result)
          return
        }
      } catch {
        // job may not have been registered yet
      }
      timer = window.setTimeout(poll, 500)
    }
    poll()
    return () => { active = false; if (timer) window.clearTimeout(timer) }
  }, [id, onDone])
  return job
}
