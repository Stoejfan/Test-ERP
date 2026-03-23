'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import { AiInput } from '@/components/ai/ai-input'
import { formatCurrency, formatDate } from '@/lib/utils'
import { Plus, ShoppingCart, TrendingUp, DollarSign } from 'lucide-react'
import Link from 'next/link'

interface SaleOrder {
  id: string
  number: string
  customer_name: string
  date: string
  status: string
  total: number
  currency: string
}

interface ListResponse<T> {
  items: T[]
  total: number
}

const statusColors: Record<string, string> = {
  draft: 'bg-gray-100 text-gray-700',
  confirmed: 'bg-blue-100 text-blue-700',
  delivered: 'bg-green-100 text-green-700',
  invoiced: 'bg-purple-100 text-purple-700',
  cancelled: 'bg-red-100 text-red-500',
}

export default function SalesPage() {
  const [orders, setOrders] = useState<SaleOrder[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<SaleOrder>>('/sales/orders')
      .then(data => setOrders(data.items ?? []))
      .catch(() => setOrders([]))
      .finally(() => setLoading(false))
  }, [])

  const totalRevenue = orders
    .filter(o => ['confirmed', 'delivered', 'invoiced'].includes(o.status))
    .reduce((sum, o) => sum + (o.total ?? 0), 0)

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Sales</h1>
          <p className="text-gray-500 text-sm mt-1">Manage sales orders and customer purchases</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          New Sale Order
        </button>
      </div>

      <AiInput placeholder="Ask about sales... e.g. 'Top customers this month' or 'Show pending orders'" module="sales" />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <div className="flex items-center gap-2 mb-1">
            <ShoppingCart className="h-4 w-4 text-gray-400" />
            <p className="text-sm text-gray-500">Total Orders</p>
          </div>
          <p className="text-2xl font-semibold">{loading ? '--' : orders.length || '--'}</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <div className="flex items-center gap-2 mb-1">
            <DollarSign className="h-4 w-4 text-gray-400" />
            <p className="text-sm text-gray-500">Total Revenue</p>
          </div>
          <p className="text-2xl font-semibold">
            {loading ? '--' : totalRevenue > 0 ? formatCurrency(totalRevenue) : '--'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <div className="flex items-center gap-2 mb-1">
            <TrendingUp className="h-4 w-4 text-gray-400" />
            <p className="text-sm text-gray-500">Pending Orders</p>
          </div>
          <p className="text-2xl font-semibold">
            {loading ? '--' : orders.filter(o => o.status === 'confirmed').length || '--'}
          </p>
        </div>
      </div>

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShoppingCart className="h-4 w-4 text-gray-400" />
            <h2 className="font-medium">Sales Orders</h2>
            <span className="text-xs text-gray-400">{orders.length} records</span>
          </div>
          <Link href="/crm/contacts" className="text-xs text-blue-600 hover:underline">
            View Contacts
          </Link>
        </div>
        {loading ? (
          <div className="text-center py-8 text-gray-400 text-sm">Loading...</div>
        ) : orders.length === 0 ? (
          <div className="text-center py-12 text-gray-400">
            <ShoppingCart className="h-8 w-8 mx-auto mb-2 opacity-30" />
            <p className="text-sm">No sales orders yet. Create your first sale order to get started.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left px-4 py-2 font-medium text-gray-600">Order #</th>
                  <th className="text-left px-4 py-2 font-medium text-gray-600">Customer</th>
                  <th className="text-left px-4 py-2 font-medium text-gray-600">Date</th>
                  <th className="text-left px-4 py-2 font-medium text-gray-600">Status</th>
                  <th className="text-left px-4 py-2 font-medium text-gray-600">Total</th>
                </tr>
              </thead>
              <tbody>
                {orders.map(order => (
                  <tr key={order.id} className="border-b hover:bg-gray-50">
                    <td className="px-4 py-3 font-medium">{order.number}</td>
                    <td className="px-4 py-3">{order.customer_name}</td>
                    <td className="px-4 py-3">{formatDate(order.date)}</td>
                    <td className="px-4 py-3">
                      <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${statusColors[order.status] ?? 'bg-gray-100 text-gray-700'}`}>
                        {order.status.charAt(0).toUpperCase() + order.status.slice(1)}
                      </span>
                    </td>
                    <td className="px-4 py-3">{formatCurrency(order.total, order.currency)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
