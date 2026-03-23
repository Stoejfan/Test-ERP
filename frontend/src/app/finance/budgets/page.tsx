'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { formatCurrency } from '@/lib/utils'
import { TrendingUp, Plus } from 'lucide-react'

interface Budget {
  id: string
  name: string
  fiscal_year: string
  total_amount: number
  spent_amount: number
  currency: string
  status: string
}

interface ListResponse<T> {
  items: T[]
  total: number
}

export default function BudgetsPage() {
  const [budgets, setBudgets] = useState<Budget[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<Budget>>('/finance/budgets')
      .then(data => setBudgets(data.items ?? []))
      .catch(() => setBudgets([]))
      .finally(() => setLoading(false))
  }, [])

  const columns = [
    { key: 'name', label: 'Budget Name' },
    { key: 'fiscal_year', label: 'Fiscal Year' },
    {
      key: 'total_amount',
      label: 'Total',
      render: (b: Budget) => formatCurrency(b.total_amount, b.currency ?? 'USD'),
    },
    {
      key: 'spent_amount',
      label: 'Spent',
      render: (b: Budget) => formatCurrency(b.spent_amount ?? 0, b.currency ?? 'USD'),
    },
    {
      key: 'remaining',
      label: 'Remaining',
      render: (b: Budget) => {
        const remaining = b.total_amount - (b.spent_amount ?? 0)
        return (
          <span className={remaining < 0 ? 'text-red-600 font-medium' : 'text-green-600'}>
            {formatCurrency(remaining, b.currency ?? 'USD')}
          </span>
        )
      },
    },
    {
      key: 'status',
      label: 'Status',
      render: (b: Budget) => (
        <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-700">
          {b.status}
        </span>
      ),
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Budgets</h1>
          <p className="text-gray-500 text-sm mt-1">Track and manage financial budgets</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          New Budget
        </button>
      </div>

      <AiInput placeholder="Ask about budgets... e.g. 'Which budgets are over limit?'" module="finance" />

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <TrendingUp className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">Budgets</h2>
          <span className="text-xs text-gray-400">{budgets.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={budgets}
          loading={loading}
          emptyMessage="No budgets found. Create your first budget to get started."
        />
      </div>
    </div>
  )
}
