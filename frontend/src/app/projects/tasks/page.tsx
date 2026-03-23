'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import type { Task } from '@/types'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { formatDate } from '@/lib/utils'
import { CheckSquare } from 'lucide-react'

interface ListResponse<T> {
  items: T[]
  total: number
}

const statusColors: Record<Task['status'], string> = {
  todo: 'bg-gray-100 text-gray-700',
  in_progress: 'bg-blue-100 text-blue-700',
  review: 'bg-yellow-100 text-yellow-700',
  done: 'bg-green-100 text-green-700',
}

const priorityColors: Record<Task['priority'], string> = {
  low: 'bg-gray-100 text-gray-600',
  medium: 'bg-yellow-100 text-yellow-700',
  high: 'bg-orange-100 text-orange-700',
  urgent: 'bg-red-100 text-red-700',
}

export default function TasksPage() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<Task>>('/projects/tasks')
      .then(data => setTasks(data.items ?? []))
      .catch(() => setTasks([]))
      .finally(() => setLoading(false))
  }, [])

  const columns = [
    {
      key: 'title',
      label: 'Task',
      render: (t: Task) => (
        <div>
          <p className="font-medium">{t.title}</p>
          {t.description && <p className="text-xs text-gray-400 mt-0.5 truncate max-w-xs">{t.description}</p>}
        </div>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      render: (t: Task) => (
        <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${statusColors[t.status]}`}>
          {t.status.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())}
        </span>
      ),
    },
    {
      key: 'priority',
      label: 'Priority',
      render: (t: Task) => (
        <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${priorityColors[t.priority]}`}>
          {t.priority.charAt(0).toUpperCase() + t.priority.slice(1)}
        </span>
      ),
    },
    {
      key: 'due_date',
      label: 'Due Date',
      render: (t: Task) => t.due_date ? formatDate(t.due_date) : '—',
    },
    {
      key: 'estimated_hours',
      label: 'Est. Hours',
      render: (t: Task) => t.estimated_hours != null ? `${t.estimated_hours}h` : '—',
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">My Tasks</h1>
          <p className="text-gray-500 text-sm mt-1">View and manage tasks assigned to you</p>
        </div>
      </div>

      <AiInput placeholder="Ask about tasks... e.g. 'Show overdue tasks' or 'What tasks are in progress?'" module="projects" />

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">To Do</p>
          <p className="text-2xl font-semibold mt-1">
            {loading ? '--' : tasks.filter(t => t.status === 'todo').length || '0'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">In Progress</p>
          <p className="text-2xl font-semibold mt-1 text-blue-600">
            {loading ? '--' : tasks.filter(t => t.status === 'in_progress').length || '0'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">In Review</p>
          <p className="text-2xl font-semibold mt-1 text-yellow-600">
            {loading ? '--' : tasks.filter(t => t.status === 'review').length || '0'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Done</p>
          <p className="text-2xl font-semibold mt-1 text-green-600">
            {loading ? '--' : tasks.filter(t => t.status === 'done').length || '0'}
          </p>
        </div>
      </div>

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <CheckSquare className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">All Tasks</h2>
          <span className="text-xs text-gray-400">{tasks.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={tasks}
          loading={loading}
          emptyMessage="No tasks assigned to you."
        />
      </div>
    </div>
  )
}
