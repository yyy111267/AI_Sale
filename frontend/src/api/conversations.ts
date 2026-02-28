import { request } from './client'

/**
 * 对话数据结构
 */
export interface Conversation {
  id: number
  customer_id: number
  channel: string
  content: string
  direction: string
  sentiment?: string
  created_at: string
}

export interface ConversationCreateInput {
  customer_id: number
  channel: string
  content: string
  direction: string
  sentiment?: string
}

/**
 * 创建对话记录
 */
export const createConversation = (data: ConversationCreateInput) => {
  return request.post<Conversation>('/conversations', data)
}

/**
 * 获取客户对话历史
 */
export const getCustomerConversations = (customerId: number, limit = 50) => {
  return request.get<Conversation[]>(`/conversations/customer/${customerId}`, {
    params: { limit }
  })
}

/**
 * 获取对话详情
 */
export const getConversationById = (conversationId: number) => {
  return request.get<Conversation>(`/conversations/${conversationId}`)
}
