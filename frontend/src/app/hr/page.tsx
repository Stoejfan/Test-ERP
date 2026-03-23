'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import type { Employee } from '@/types'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { Plus, Users, Calendar } from 'lucide-react'
import Link from 'next/link'

interface ListResponse<T> {
  items: T[]
  total: number
}

const statusColors: Record<string, string> = {
  active: 'bg-green-100 text-green-700',
  inactive: 'bg-gray-100 text-gray-500',
  on_leave: 'bg-yellow-100 text-yellow-700',
}

export default function HrPage() {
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
    {
      key: 'employee_number',
      label: 'Emp #',
    },
    {
      key: 'full_name',
      label: 'Name',
      render: (e: Employee) => `${e.first_name} ${e.last_name}`,
    },
    { key: 'email', label: 'Email' },
    {
      key: 'position',
      label: 'Position',
      render: (e: Employee) => e.position ?? '—',
    },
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
          <h1 className="text-2xl font-semibold">Human Resources</h1>
          <p className="text-gray-500 text-sm mt-1">Manage employees, leave, and HR operations</p>
        </div>
        <div className="flex items-center gap-2">
          <Link href="/hr/employees" className="border rounded-md px-4 py-2 text-sm font-medium hover:bg-gray-50">
            All Employees
          </Link>
          <Link href="/hr/leave" className="border rounded-md px-4 py-2 text-sm font-medium hover:bg-gray-50">
            Leave Requests
          </Link>
          <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
            <Plus className="h-4 w-4" />
            Add Employee
          </button>
        </div>
      </div>

      <AiInput placeholder="Ask about HR... e.g. 'Who is on leave this week?' or 'Show new hires'" module="hr" />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Total Employees</p>
          <p className="text-2xl font-semibold mt-1">
            {loading ? '--' : employees.length || '--'}
          </p>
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

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border">
          <div className="p-4 border-b flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Users className="h-4 w-4 text-gray-400" />
              <h2 className="font-medium">Employees</h2>
            </div>
            <Link href="/hr/employees" className="text-xs text-blue-600 hover:underline">View all</Link>
          </div>
          <DataTable
            columns={columns}
            data={employees}
            loading={loading}
            emptyMessage="No employees found"
          />
        </div>

        <div className="bg-white rounded-lg border">
          <div className="p-4 border-b flex items-center gap-2">
            <Calendar className="h-4 w-4 text-gray-400" />
            <h2 className="font-medium">Pending Leave Requests</h2>
          </div>
          <div className="p-4">
            <p className="text-sm text-gray-400 text-center py-4">No pending leave requests</p>
          </div>
        </div>
      </div>
    </div>
  )
}
