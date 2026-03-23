'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import { formatDate } from '@/lib/utils'
import type { Contact, Deal } from '@/types'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { Plus, Users, TrendingUp } from 'lucide-react'
import Link from 'next/link'

interface ListResponse<T> {
  items: T[]
  total: number
}

export default function CrmPage() {
  const [contacts, setContacts] = useState<Contact[]>([])
  const [deals, setDeals] = useState<Deal[]>([])
  const [loadingContacts, setLoadingContacts] = useState(true)
  const [loadingDeals, setLoadingDeals] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<Contact>>('/crm/contacts')
      .then(data => setContacts((data.items ?? []).slice(0, 5)))
      .catch(() => setContacts([]))
      .finally(() => setLoadingContacts(false))

    api
      .get<ListResponse<Deal>>('/crm/deals')
      .then(data => setDeals((data.items ?? []).slice(0, 5)))
      .catch(() => setDeals([]))
      .finally(() => setLoadingDeals(false))
  }, [])

  const contactColumns = [
    { key: 'name', label: 'Name' },
    { key: 'email', label: 'Email', render: (c: Contact) => c.email ?? '—' },
    { key: 'phone', label: 'Phone', render: (c: Contact) => c.phone ?? '—' },
    {
      key: 'type',
      label: 'Type',
      render: (c: Contact) => (
        <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${c.type === 'company' ? 'bg-purple-100 text-purple-700' : 'bg-blue-100 text-blue-700'}`}>
          {c.type.charAt(0).toUpperCase() + c.type.slice(1)}
        </span>
      ),
    },
  ]

  const dealColumns = [
    { key: 'name', label: 'Deal' },
    { key: 'stage', label: 'Stage' },
    {
      key: 'value',
      label: 'Value',
      render: (d: Deal) => d.value != null ? `$${d.value.toLocaleString()}` : '—',
    },
    {
      key: 'probability',
      label: 'Probability',
      render: (d: Deal) => `${d.probability}%`,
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
          <h1 className="text-2xl font-semibold">CRM</h1>
          <p className="text-gray-500 text-sm mt-1">Manage contacts, deals, and customer relationships</p>
        </div>
        <div className="flex items-center gap-2">
          <Link href="/crm/contacts" className="border rounded-md px-4 py-2 text-sm font-medium hover:bg-gray-50">
            All Contacts
          </Link>
          <Link href="/crm/deals" className="border rounded-md px-4 py-2 text-sm font-medium hover:bg-gray-50">
            All Deals
          </Link>
          <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
            <Plus className="h-4 w-4" />
            New Deal
          </button>
        </div>
      </div>

      <AiInput placeholder="Ask about CRM... e.g. 'Show open deals' or 'Contacts added this week'" module="crm" />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Total Contacts</p>
          <p className="text-2xl font-semibold mt-1">--</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Open Deals</p>
          <p className="text-2xl font-semibold mt-1">--</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Pipeline Value</p>
          <p className="text-2xl font-semibold mt-1">--</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border">
          <div className="p-4 border-b flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Users className="h-4 w-4 text-gray-400" />
              <h2 className="font-medium">Recent Contacts</h2>
            </div>
            <Link href="/crm/contacts" className="text-xs text-blue-600 hover:underline">View all</Link>
          </div>
          <DataTable
            columns={contactColumns}
            data={contacts}
            loading={loadingContacts}
            emptyMessage="No contacts yet"
          />
        </div>

        <div className="bg-white rounded-lg border">
          <div className="p-4 border-b flex items-center justify-between">
            <div className="flex items-center gap-2">
              <TrendingUp className="h-4 w-4 text-gray-400" />
              <h2 className="font-medium">Recent Deals</h2>
            </div>
            <Link href="/crm/deals" className="text-xs text-blue-600 hover:underline">View all</Link>
          </div>
          <DataTable
            columns={dealColumns}
            data={deals}
            loading={loadingDeals}
            emptyMessage="No deals yet"
          />
        </div>
      </div>
    </div>
  )
}
