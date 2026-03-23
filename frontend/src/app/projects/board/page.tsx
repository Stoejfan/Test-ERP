'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import type { Task } from '@/types'
import { AiInput } from '@/components/ai/ai-input'

interface ListResponse<T> {
  items: T[]
  total: number
}

const columns = [
  { id: 'todo' as Task['status'], label: 'To Do', color: 'bg-gray-100' },
  { id: 'in_progress' as Task['status'], label: 'In Progress', color: 'bg-blue-100' },
  { id: 'review' as Task['status'], label: 'Review', color: 'bg-yellow-100' },
  { id: 'done' as Task['status'], label: 'Done', color: 'bg-green-100' },
]

const priorityColors: Record<Task['priority'], string> = {
  low: 'text-gray-500',
  medium: 'text-yellow-600',
  high: 'text-orange-600',
  urgent: 'text-red-600',
}

export default function BoardPage() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<Task>>('/projects/tasks')
      .then(data => setTasks(data.items ?? []))
      .catch(() => setTasks([]))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Project Board</h1>
        <p className="text-gray-500 text-sm mt-1">Kanban view of all tasks</p>
      </div>

      <AiInput placeholder="Ask about tasks... e.g. 'Move task X to in progress'" module="projects" />

      {loading ? (
        <div className="text-center py-12 text-gray-400 text-sm">Loading board...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {columns.map(col => {
            const colTasks = tasks.filter(t => t.status === col.id)
            return (
              <div key={col.id} className="flex flex-col gap-2">
                <div className={`px-3 py-2 rounded-md ${col.color} flex items-center justify-between`}>
                  <span className="text-sm font-medium">{col.label}</span>
                  <span className="text-xs bg-white rounded-full px-2 py-0.5">{colTasks.length}</span>
                </div>
                <div className="flex flex-col gap-2">
                  {colTasks.length === 0 ? (
                    <div className="border border-dashed rounded-md p-4 text-xs text-gray-400 text-center">
                      No tasks
                    </div>
                  ) : (
                    colTasks.map(task => (
                      <div key={task.id} className="bg-white border rounded-md p-3 hover:shadow-sm transition-shadow cursor-pointer">
                        <p className="text-sm font-medium">{task.title}</p>
                        {task.description && (
                          <p className="text-xs text-gray-400 mt-1 line-clamp-2">{task.description}</p>
                        )}
                        <div className="flex items-center justify-between mt-2">
                          <span className={`text-xs font-medium ${priorityColors[task.priority]}`}>
                            {task.priority.charAt(0).toUpperCase() + task.priority.slice(1)}
                          </span>
                          {task.due_date && (
                            <span className="text-xs text-gray-400">
                              {new Date(task.due_date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                            </span>
                          )}
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
