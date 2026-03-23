'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import type { Employee } from '@/types'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { Plus, Users } from 'lucide-react'

interface ListResponse<T> {
  items: T[]
  total: number
}

const statusColors: Record<string, string> = {
  active: 'bg-green-100 text-green-700',
  inactive: 'bg-gray-100 text-gray-500',
  on_leave: 'bg-yellow-100 text-yellow-700',
}

export default function EmployeesPage() {
  const [employees, setEmployees] = useState<Employee[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<Employee>>('/hr/employees')
      .then(data => setEmployees(data.items ?? []))
      .catch(() => setEmployees([]))
      .finally(() => setLoading(false))
  }, [])

  const columns = [
    { key: 'employee_number', label: 'Emp #' },
    {
      key: 'full_name',
      label: 'Name',
      render: (e: Employee) => (
        <span className="font-medium">{e.first_name} {e.last_name}</span>
      ),
    },
    { key: 'email', label: 'Email' },
    { key: 'position', label: 'Position', render: (e: Employee) => e.position ?? '—' },
    {
      key: 'status',
      label: 'Status',
      render: (e: Employee) => {
        const color = statusColors[e.status] ?? 'bg-gray-100 text-gray-700'
        return (
          <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${color}`}>
            {e.status.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())}
          </span>
        )
      },
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Employees</h1>
          <p className="text-gray-500 text-sm mt-1">Manage your workforce</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          Add Employee
        </button>
      </div>

      <AiInput placeholder="Ask about employees... e.g. 'Show all active employees' or 'Who joined recently?'" module="hr" />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Total Employees</p>
          <p className="text-2xl font-semibold mt-1">{loading ? '--' : employees.length || '--'}</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Active</p>
          <p className="text-2xl font-semibold mt-1 text-green-600">
            {loading ? '--' : employees.filter(e => e.status === 'active').length || '--'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">On Leave</p>
          <p className="text-2xl font-semibold mt-1 text-yellow-600">
            {loading ? '--' : employees.filter(e => e.status === 'on_leave').length || '--'}
          </p>
        </div>
      </div>

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <Users className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">All Employees</h2>
          <span className="text-xs text-gray-400">{employees.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={employees}
          loading={loading}
          emptyMessage="No employees found."
        />
      </div>
    </div>
  )
}
