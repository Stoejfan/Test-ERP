'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { formatCurrency } from '@/lib/utils'
import { BookOpen, Plus } from 'lucide-react'

interface Account {
  id: string
  code: string
  name: string
  type: string
  balance: number
  currency: string
}

interface ListResponse<T> {
  items: T[]
  total: number
}

export default function AccountsPage() {
  const [accounts, setAccounts] = useState<Account[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<Account>>('/finance/accounts')
      .then(data => setAccounts(data.items ?? []))
      .catch(() => setAccounts([]))
      .finally(() => setLoading(false))
  }, [])

  const columns = [
    { key: 'code', label: 'Code' },
    { key: 'name', label: 'Account Name' },
    { key: 'type', label: 'Type' },
    {
      key: 'balance',
      label: 'Balance',
      render: (a: Account) => formatCurrency(a.balance, a.currency ?? 'USD'),
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Chart of Accounts</h1>
          <p className="text-gray-500 text-sm mt-1">View and manage your accounts</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          New Account
        </button>
      </div>

      <AiInput placeholder="Ask about accounts... e.g. 'What is the balance of account 1000?'" module="finance" />

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <BookOpen className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">Accounts</h2>
          <span className="text-xs text-gray-400">{accounts.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={accounts}
          loading={loading}
          emptyMessage="No accounts found."
        />
      </div>
    </div>
  )
}
