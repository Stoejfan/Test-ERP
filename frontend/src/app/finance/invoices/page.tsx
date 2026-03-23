'use client'

import { useEffect, useState } from 'react'
import { DataTable } from '@/components/shared/data-table'
import { AiInput } from '@/components/ai/ai-input'
import { api } from '@/lib/api'
import { formatCurrency, formatDate } from '@/lib/utils'
import type { Invoice } from '@/types'
import { Plus } from 'lucide-react'

const statusColors: Record<Invoice['status'], string> = {
  draft: 'bg-gray-100 text-gray-700',
  sent: 'bg-blue-100 text-blue-700',
  paid: 'bg-green-100 text-green-700',
  overdue: 'bg-red-100 text-red-700',
  cancelled: 'bg-gray-100 text-gray-500',
}

interface InvoiceListResponse {
  items: Invoice[]
  total: number
}

export default function InvoicesPage() {
  const [invoices, setInvoices] = useState<Invoice[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<InvoiceListResponse>('/finance/invoices')
      .then(data => setInvoices(data.items ?? []))
      .catch(() => setInvoices([]))
      .finally(() => setLoading(false))
  }, [])

  const columns = [
    { key: 'number', label: 'Invoice #' },
    { key: 'contact_name', label: 'Contact' },
    {
      key: 'total',
      label: 'Amount',
      render: (inv: Invoice) => formatCurrency(inv.total, inv.currency),
    },
    {
      key: 'status',
      label: 'Status',
      render: (inv: Invoice) => (
        <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${statusColors[inv.status]}`}>
          {inv.status.charAt(0).toUpperCase() + inv.status.slice(1)}
        </span>
      ),
    },
    {
      key: 'due_date',
      label: 'Due Date',
      render: (inv: Invoice) => inv.due_date ? formatDate(inv.due_date) : '—',
    },
    {
      key: 'date',
      label: 'Invoice Date',
      render: (inv: Invoice) => formatDate(inv.date),
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Invoices</h1>
          <p className="text-gray-500 text-sm mt-1">Manage customer invoices and vendor bills</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          New Invoice
        </button>
      </div>

      <AiInput placeholder="Ask about invoices... e.g. 'Show overdue invoices' or 'Total receivable this month'" module="finance" />

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-4">
          <h2 className="font-medium">All Invoices</h2>
          <span className="text-xs text-gray-400">{invoices.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={invoices}
          loading={loading}
          emptyMessage="No invoices found. Create your first invoice to get started."
        />
      </div>
    </div>
  )
}
