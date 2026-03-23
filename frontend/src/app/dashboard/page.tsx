'use client'

import { MetricCard } from '@/components/shared/metric-card'
import { AiInput } from '@/components/ai/ai-input'

export default function DashboardPage() {
  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Good morning</h1>
        <p className="text-gray-500 text-sm mt-1">Here&apos;s what&apos;s happening today</p>
      </div>

      <AiInput placeholder="Ask anything... e.g. 'Show me overdue invoices' or 'Create a task for John'" />

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard title="Open Invoices" value="--" subtitle="Finance" href="/finance/invoices" />
        <MetricCard title="Active Projects" value="--" subtitle="Projects" href="/projects" />
        <MetricCard title="Open Deals" value="--" subtitle="CRM" href="/crm/deals" />
        <MetricCard title="Low Stock Items" value="--" subtitle="Inventory" href="/inventory" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg border p-4">
          <h2 className="font-medium mb-3">Recent Invoices</h2>
          <p className="text-sm text-gray-400">No recent invoices</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <h2 className="font-medium mb-3">My Tasks</h2>
          <p className="text-sm text-gray-400">No tasks assigned</p>
        </div>
      </div>
    </div>
  )
}
