'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import type { Deal } from '@/types'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { formatDate, formatCurrency } from '@/lib/utils'
import { Plus, TrendingUp } from 'lucide-react'

interface ListResponse<T> {
  items: T[]
  total: number
}

const stageColors: Record<string, string> = {
  prospecting: 'bg-gray-100 text-gray-700',
  qualification: 'bg-blue-100 text-blue-700',
  proposal: 'bg-yellow-100 text-yellow-700',
  negotiation: 'bg-orange-100 text-orange-700',
  'closed won': 'bg-green-100 text-green-700',
  'closed lost': 'bg-red-100 text-red-500',
}

export default function DealsPage() {
  const [deals, setDeals] = useState<Deal[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<Deal>>('/crm/deals')
      .then(data => setDeals(data.items ?? []))
      .catch(() => setDeals([]))
      .finally(() => setLoading(false))
  }, [])

  const totalPipelineValue = deals
    .filter(d => !['closed lost'].includes(d.stage?.toLowerCase() ?? ''))
    .reduce((sum, d) => sum + (d.value ?? 0), 0)

  const columns = [
    { key: 'name', label: 'Deal Name', render: (d: Deal) => <span className="font-medium">{d.name}</span> },
    {
      key: 'stage',
      label: 'Stage',
      render: (d: Deal) => {
        const color = stageColors[d.stage?.toLowerCase() ?? ''] ?? 'bg-gray-100 text-gray-700'
        return (
          <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${color}`}>
            {d.stage}
          </span>
        )
      },
    },
    {
      key: 'value',
      label: 'Value',
      render: (d: Deal) => d.value != null ? formatCurrency(d.value) : '—',
    },
    {
      key: 'probability',
      label: 'Probability',
      render: (d: Deal) => (
        <div className="flex items-center gap-2">
          <div className="flex-1 bg-gray-200 rounded-full h-1.5 w-16">
            <div
              className="bg-blue-500 h-1.5 rounded-full"
              style={{ width: `${d.probability}%` }}
            />
          </div>
          <span>{d.probability}%</span>
        </div>
      ),
    },
    {
      key: 'expected_close',
      label: 'Close Date',
      render: (d: Deal) => d.expected_close ? formatDate(d.expected_close) : '—',
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Deals</h1>
          <p className="text-gray-500 text-sm mt-1">Track your sales pipeline and opportunities</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          New Deal
        </button>
      </div>

      <AiInput placeholder="Ask about deals... e.g. 'Show deals closing this month' or 'Top deals by value'" module="crm" />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Total Deals</p>
          <p className="text-2xl font-semibold mt-1">{loading ? '--' : deals.length || '--'}</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Pipeline Value</p>
          <p className="text-2xl font-semibold mt-1">
            {loading ? '--' : totalPipelineValue > 0 ? formatCurrency(totalPipelineValue) : '--'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Won This Month</p>
          <p className="text-2xl font-semibold mt-1 text-green-600">--</p>
        </div>
      </div>

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <TrendingUp className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">All Deals</h2>
          <span className="text-xs text-gray-400">{deals.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={deals}
          loading={loading}
          emptyMessage="No deals found. Create your first deal to get started."
        />
      </div>
    </div>
  )
}
