'use client'

import { useEffect, useState } from 'react'
import { DataTable } from '@/components/shared/data-table'
import { AiInput } from '@/components/ai/ai-input'
import { api } from '@/lib/api'
import { formatDate } from '@/lib/utils'
import type { Project } from '@/types'
import { Plus, FolderKanban } from 'lucide-react'
import Link from 'next/link'

const statusColors: Record<Project['status'], string> = {
  active: 'bg-green-100 text-green-700',
  completed: 'bg-blue-100 text-blue-700',
  on_hold: 'bg-yellow-100 text-yellow-700',
  cancelled: 'bg-gray-100 text-gray-500',
}

interface ProjectListResponse {
  items: Project[]
  total: number
}

export default function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ProjectListResponse>('/projects/projects')
      .then(data => setProjects(data.items ?? []))
      .catch(() => setProjects([]))
      .finally(() => setLoading(false))
  }, [])

  const columns = [
    {
      key: 'name',
      label: 'Project',
      render: (p: Project) => (
        <div>
          <p className="font-medium">{p.name}</p>
          {p.description && <p className="text-xs text-gray-400 mt-0.5 truncate max-w-xs">{p.description}</p>}
        </div>
      ),
    },
    {
      key: 'status',
      label: 'Status',
      render: (p: Project) => (
        <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${statusColors[p.status]}`}>
          {p.status.replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase())}
        </span>
      ),
    },
    {
      key: 'start_date',
      label: 'Start Date',
      render: (p: Project) => p.start_date ? formatDate(p.start_date) : '—',
    },
    {
      key: 'end_date',
      label: 'End Date',
      render: (p: Project) => p.end_date ? formatDate(p.end_date) : '—',
    },
    {
      key: 'budget',
      label: 'Budget',
      render: (p: Project) => p.budget != null ? `$${p.budget.toLocaleString()}` : '—',
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Projects</h1>
          <p className="text-gray-500 text-sm mt-1">Track projects, tasks, and team progress</p>
        </div>
        <div className="flex items-center gap-2">
          <Link
            href="/projects/tasks"
            className="border rounded-md px-4 py-2 text-sm font-medium hover:bg-gray-50"
          >
            My Tasks
          </Link>
          <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
            <Plus className="h-4 w-4" />
            New Project
          </button>
        </div>
      </div>

      <AiInput placeholder="Ask about projects... e.g. 'Show active projects' or 'What tasks are overdue?'" module="projects" />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Active Projects</p>
          <p className="text-2xl font-semibold mt-1">
            {projects.filter(p => p.status === 'active').length || '--'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Completed</p>
          <p className="text-2xl font-semibold mt-1">
            {projects.filter(p => p.status === 'completed').length || '--'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">On Hold</p>
          <p className="text-2xl font-semibold mt-1 text-yellow-600">
            {projects.filter(p => p.status === 'on_hold').length || '--'}
          </p>
        </div>
      </div>

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <FolderKanban className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">All Projects</h2>
          <span className="text-xs text-gray-400">{projects.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={projects}
          loading={loading}
          emptyMessage="No projects found. Create your first project to get started."
        />
      </div>
    </div>
  )
}
