'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import type { Contact } from '@/types'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { Plus, Users } from 'lucide-react'

interface ListResponse<T> {
  items: T[]
  total: number
}

export default function ContactsPage() {
  const [contacts, setContacts] = useState<Contact[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<Contact>>('/crm/contacts')
      .then(data => setContacts(data.items ?? []))
      .catch(() => setContacts([]))
      .finally(() => setLoading(false))
  }, [])

  const columns = [
    {
      key: 'name',
      label: 'Name',
      render: (c: Contact) => <span className="font-medium">{c.name}</span>,
    },
    {
      key: 'type',
      label: 'Type',
      render: (c: Contact) => (
        <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${c.type === 'company' ? 'bg-purple-100 text-purple-700' : 'bg-blue-100 text-blue-700'}`}>
          {c.type.charAt(0).toUpperCase() + c.type.slice(1)}
        </span>
      ),
    },
    { key: 'email', label: 'Email', render: (c: Contact) => c.email ?? '—' },
    { key: 'phone', label: 'Phone', render: (c: Contact) => c.phone ?? '—' },
    { key: 'company', label: 'Company', render: (c: Contact) => c.company ?? '—' },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Contacts</h1>
          <p className="text-gray-500 text-sm mt-1">Manage people and companies</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          New Contact
        </button>
      </div>

      <AiInput placeholder="Ask about contacts... e.g. 'Show all companies' or 'Find contact by email'" module="crm" />

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <Users className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">All Contacts</h2>
          <span className="text-xs text-gray-400">{contacts.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={contacts}
          loading={loading}
          emptyMessage="No contacts found. Add your first contact to get started."
        />
      </div>
    </div>
  )
}
