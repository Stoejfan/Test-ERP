export interface User {
  id: string
  email: string
  full_name: string
  is_active: boolean
}

export interface Invoice {
  id: string
  number: string
  type: 'payable' | 'receivable'
  contact_name: string
  contact_email?: string
  date: string
  due_date?: string
  status: 'draft' | 'sent' | 'paid' | 'overdue' | 'cancelled'
  total: number
  currency: string
}

export interface Project {
  id: string
  name: string
  description?: string
  status: 'active' | 'completed' | 'on_hold' | 'cancelled'
  start_date?: string
  end_date?: string
  budget?: number
}

export interface Task {
  id: string
  project_id: string
  title: string
  description?: string
  status: 'todo' | 'in_progress' | 'review' | 'done'
  priority: 'low' | 'medium' | 'high' | 'urgent'
  due_date?: string
  estimated_hours?: number
}

export interface Contact {
  id: string
  type: 'person' | 'company'
  name: string
  email?: string
  phone?: string
  company?: string
}

export interface Deal {
  id: string
  name: string
  stage: string
  value?: number
  probability: number
  expected_close?: string
}

export interface Employee {
  id: string
  employee_number: string
  first_name: string
  last_name: string
  email: string
  position?: string
  status: string
}

export interface Product {
  id: string
  sku: string
  name: string
  category?: string
  unit_price: number
  min_stock_level: number
}
