export interface Figure {
  data: any[]
  layout: Record<string, any>
}

export interface SimulationResult {
  simulation_id: string
  status: string
  created_at: string
  prompt: string
  intent: Record<string, any>
  physics_model: Record<string, any>
  execution_plan: Array<Record<string, any>>
  tool_calls: Array<{
    tool_name: string
    input_parameters: Record<string, any>
    execution_status: string
    execution_time: number
    output_summary: Record<string, any>
    error: string | null
    started_at: string
  }>
  logs: Array<{ timestamp: string; stage: string; message: string; level: string }>
  results: Record<string, any>
  visualizations: Record<string, Figure>
  analysis: {
    metrics: Record<string, any>
    verification: string
    warnings: string[]
    limitations: string[]
    from_cache?: boolean
    cache_key?: string
  }
  report: string
  error: string | null
}

export interface ExperimentSummary {
  simulation_id: string
  created_at: string
  prompt: string
  status: string
  physics_model: string
  solver: string
  summary: Record<string, any>
}
