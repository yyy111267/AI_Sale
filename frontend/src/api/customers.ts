import { request } from './client'

/**
 * 客户数据结构
 */
export interface Customer {
  id: number
  name: string
  website?: string
  industry?: string
  size?: string
  financing?: string
  status?: string
  current_stage?: string
  ai_score?: number
  win_rate?: number
  assigned_to?: string
  expected_revenue?: number
  close_date?: string
  created_at?: string
  updated_at?: string
}

export interface Contact {
  id: number
  customer_id: number
  name: string
  position?: string
  email?: string
  phone?: string
  wechat?: string
  is_decision_maker: boolean
  created_at?: string
}

export interface CustomerCreateInput {
  name: string
  website?: string
  industry?: string
  size?: string
  financing?: string
  status?: string
  current_stage?: string
}

export interface CustomerUpdateInput {
  name?: string
  website?: string
  industry?: string
  size?: string
  financing?: string
  status?: string
  current_stage?: string
  ai_score?: number
  win_rate?: number
  assigned_to?: string
  expected_revenue?: number
  close_date?: string
}

export interface ContactCreateInput {
  name: string
  position?: string
  email?: string
  phone?: string
  wechat?: string
  is_decision_maker?: boolean
}

export interface GetCustomersParams {
  skip?: number
  limit?: number
  status?: string
  current_stage?: string
}

/**
 * 获取客户列表
 */
export const getCustomers = (params?: GetCustomersParams) => {
  return request.get<Customer[]>('/customers', { params })
}

/**
 * 获取客户详情
 */
export const getCustomerById = (customerId: number) => {
  return request.get<Customer>(`/customers/${customerId}`)
}

/**
 * 创建客户
 */
export const createCustomer = (data: CustomerCreateInput) => {
  return request.post<Customer>('/customers', data)
}

/**
 * 更新客户
 */
export const updateCustomer = (customerId: number, data: CustomerUpdateInput) => {
  return request.put<Customer>(`/customers/${customerId}`, data)
}

/**
 * 删除客户
 */
export const deleteCustomer = (customerId: number) => {
  return request.delete(`/customers/${customerId}`)
}

/**
 * 获取客户联系人列表
 */
export const getCustomerContacts = (customerId: number) => {
  return request.get<Contact[]>(`/customers/${customerId}/contacts`)
}

/**
 * 创建联系人
 */
export const createContact = (customerId: number, data: ContactCreateInput) => {
  return request.post<Contact>(`/customers/${customerId}/contacts`, data)
}
