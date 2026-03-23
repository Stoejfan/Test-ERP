'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { formatDate } from '@/lib/utils'
import { Plus, Calendar } from 'lucide-react'

interface LeaveRequest {
  id: string
  employee_name: string
  leave_type: string
  start_date: string
  end_date: string
  days: number
  status: 'pending' | 'approved' | 'rejected'
  reason?: string
}

interface ListResponse<T> {
  items: T[]
  total: number
}

const statusColors: Record<LeaveRequest['status'], string> = {
  pending: 'bg-yellow-100 text-yellow-700',
  approved: 'bg-green-100 text-green-700',
  rejected: 'bg-red-100 text-red-600',
}

export default function LeavePage() {
  const [requests, setRequests] = useState<LeaveRequest[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<LeaveRequest>>('/hr/leave-requests')
      .then(data => setRequests(data.items ?? []))
      .catch(() => setRequests([]))
      .finally(() => setLoading(false))
  }, [])

  const columns = [
    { key: 'employee_name', label: 'Employee' },
    { key: 'leave_type', label: 'Leave Type' },
    { key: 'start_date', label: 'From', render: (r: LeaveRequest) => formatDate(r.start_date) },
    { key: 'end_date', label: 'To', render: (r: LeaveRequest) => formatDate(r.end_date) },
    { key: 'days', label: 'Days' },
    {
      key: 'status',
      label: 'Status',
      render: (r: LeaveRequest) => (
        <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${statusColors[r.status]}`}>
          {r.status.charAt(0).toUpperCase() + r.status.slice(1)}
        </span>
      ),
    },
  ]

  const pending = requests.filter(r => r.status === 'pending').length

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Leave Requests</h1>
          <p className="text-gray-500 text-sm mt-1">Manage employee leave and time-off requests</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          New Request
        </button>
      </div>

      <AiInput placeholder="Ask about leave... e.g. 'Who is on leave this week?' or 'Show pending requests'" module="hr" />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Pending Approval</p>
          <p className="text-2xl font-semibold mt-1 text-yellow-600">{loading ? '--' : pending || '0'}</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Approved (this month)</p>
          <p className="text-2xl font-semibold mt-1 text-green-600">
            {loading ? '--' : requests.filter(r => r.status === 'approved').length || '0'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Total Requests</p>
          <p className="text-2xl font-semibold mt-1">{loading ? '--' : requests.length || '0'}</p>
        </div>
      </div>

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <Calendar className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">Leave Requests</h2>
          <span className="text-xs text-gray-400">{requests.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={requests}
          loading={loading}
          emptyMessage="No leave requests found."
        />
      </div>
    </div>
  )
}
