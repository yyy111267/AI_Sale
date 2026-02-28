import { request } from './client'

/**
 * Agent 请求和响应类型
 */

export interface MiningRequest {
  query: string
  filters?: Record<string, any>
}

export interface MiningResponse {
  success: boolean
  leads: any[]
  count: number
}

export interface EnrichResponse {
  success: boolean
  enriched_data: {
    name: string
    website?: string
    industry?: string
    size?: string
    financing?: string
    location?: string
    business_info?: Record<string, any>
    risk_info?: Record<string, any>
  }
}

export interface ScoreResponse {
  success: boolean
  ai_score: number
  recommendation: string
  summary: string
  rationale: string
}

export interface SuggestRequest {
  customer_id: number
  conversation_content: string
  context?: Record<string, any>
}

export interface SuggestResponse {
  success: boolean
  suggested_response: string
  sentiment: string
  win_rate: number
  risk_alerts: string[]
  intent?: string
  objection_type?: string
}

/**
 * Data Agent - 挖掘线索
 */
export const mineLeads = (data: MiningRequest) => {
  return request.post<MiningResponse>('/agents/data/mining', data)
}

/**
 * Data Agent - 补全客户数据
 */
export const enrichCustomer = (customerId: number) => {
  return request.post<EnrichResponse>(`/agents/data/enrich/${customerId}`)
}

/**
 * SDR Agent - 评分
 */
export const scoreCustomer = (customerId: number) => {
  return request.post<ScoreResponse>(`/agents/sdr/score/${customerId}`)
}

/**
 * Sales Agent - 获取建议
 */
export const getSalesSuggestion = (data: SuggestRequest) => {
  return request.post<SuggestResponse>('/agents/sales/suggest', data)
}
