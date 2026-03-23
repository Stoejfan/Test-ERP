'use client'

import { useEffect, useState } from 'react'
import { api } from '@/lib/api'
import type { Product } from '@/types'
import { AiInput } from '@/components/ai/ai-input'
import { DataTable } from '@/components/shared/data-table'
import { formatCurrency } from '@/lib/utils'
import { Plus, Package, AlertTriangle } from 'lucide-react'

interface ListResponse<T> {
  items: T[]
  total: number
}

interface InventoryItem extends Product {
  quantity_on_hand?: number
}

export default function InventoryPage() {
  const [products, setProducts] = useState<InventoryItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api
      .get<ListResponse<InventoryItem>>('/inventory/products')
      .then(data => setProducts(data.items ?? []))
      .catch(() => setProducts([]))
      .finally(() => setLoading(false))
  }, [])

  const lowStockItems = products.filter(
    p => p.quantity_on_hand != null && p.quantity_on_hand <= p.min_stock_level
  )

  const columns = [
    { key: 'sku', label: 'SKU' },
    {
      key: 'name',
      label: 'Product',
      render: (p: InventoryItem) => (
        <div>
          <p className="font-medium">{p.name}</p>
          {p.category && <p className="text-xs text-gray-400">{p.category}</p>}
        </div>
      ),
    },
    {
      key: 'unit_price',
      label: 'Unit Price',
      render: (p: InventoryItem) => formatCurrency(p.unit_price),
    },
    {
      key: 'quantity_on_hand',
      label: 'In Stock',
      render: (p: InventoryItem) => {
        const qty = p.quantity_on_hand ?? 0
        const isLow = qty <= p.min_stock_level
        return (
          <span className={isLow ? 'text-red-600 font-medium' : ''}>
            {qty}
            {isLow && <AlertTriangle className="h-3 w-3 inline ml-1" />}
          </span>
        )
      },
    },
    {
      key: 'min_stock_level',
      label: 'Min Stock',
      render: (p: InventoryItem) => p.min_stock_level,
    },
  ]

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Inventory</h1>
          <p className="text-gray-500 text-sm mt-1">Manage products, stock levels, and movements</p>
        </div>
        <button className="flex items-center gap-2 bg-blue-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-blue-700">
          <Plus className="h-4 w-4" />
          Add Product
        </button>
      </div>

      <AiInput placeholder="Ask about inventory... e.g. 'What items are low on stock?' or 'Show products in category X'" module="inventory" />

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Total Products</p>
          <p className="text-2xl font-semibold mt-1">
            {loading ? '--' : products.length || '--'}
          </p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Low Stock Items</p>
          <p className="text-2xl font-semibold mt-1 text-red-600">
            {loading ? '--' : lowStockItems.length || '0'}
          </p>
          <p className="text-xs text-gray-400 mt-1">Below minimum level</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Out of Stock</p>
          <p className="text-2xl font-semibold mt-1 text-red-700">
            {loading ? '--' : products.filter(p => (p.quantity_on_hand ?? 0) === 0).length || '0'}
          </p>
        </div>
      </div>

      {lowStockItems.length > 0 && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start gap-3">
          <AlertTriangle className="h-5 w-5 text-red-500 shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-medium text-red-800">{lowStockItems.length} item(s) are low on stock</p>
            <p className="text-sm text-red-600 mt-0.5">Consider reordering: {lowStockItems.slice(0, 3).map(p => p.name).join(', ')}{lowStockItems.length > 3 ? ` and ${lowStockItems.length - 3} more` : ''}</p>
          </div>
        </div>
      )}

      <div className="bg-white rounded-lg border">
        <div className="p-4 border-b flex items-center gap-3">
          <Package className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">Products</h2>
          <span className="text-xs text-gray-400">{products.length} records</span>
        </div>
        <DataTable
          columns={columns}
          data={products}
          loading={loading}
          emptyMessage="No products found. Add your first product to get started."
        />
      </div>
    </div>
  )
}
