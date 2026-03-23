import Link from 'next/link'
import { DollarSign, FileText, BookOpen, TrendingUp } from 'lucide-react'

export default function FinancePage() {
  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Finance</h1>
        <p className="text-gray-500 text-sm mt-1">Manage invoices, accounts, and financial records</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <Link href="/finance/invoices" className="bg-white rounded-lg border p-5 hover:shadow-sm transition-shadow group">
          <div className="flex items-center gap-3 mb-3">
            <div className="p-2 bg-blue-50 rounded-md">
              <FileText className="h-5 w-5 text-blue-600" />
            </div>
            <h2 className="font-medium group-hover:text-blue-600">Invoices</h2>
          </div>
          <p className="text-sm text-gray-500">View and manage customer invoices and vendor bills</p>
        </Link>

        <Link href="/finance/accounts" className="bg-white rounded-lg border p-5 hover:shadow-sm transition-shadow group">
          <div className="flex items-center gap-3 mb-3">
            <div className="p-2 bg-green-50 rounded-md">
              <BookOpen className="h-5 w-5 text-green-600" />
            </div>
            <h2 className="font-medium group-hover:text-blue-600">Accounts</h2>
          </div>
          <p className="text-sm text-gray-500">Chart of accounts and account balances</p>
        </Link>

        <Link href="/finance/budgets" className="bg-white rounded-lg border p-5 hover:shadow-sm transition-shadow group">
          <div className="flex items-center gap-3 mb-3">
            <div className="p-2 bg-purple-50 rounded-md">
              <TrendingUp className="h-5 w-5 text-purple-600" />
            </div>
            <h2 className="font-medium group-hover:text-blue-600">Budgets</h2>
          </div>
          <p className="text-sm text-gray-500">Track and manage financial budgets</p>
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Total Receivable</p>
          <p className="text-2xl font-semibold mt-1">--</p>
          <p className="text-xs text-gray-400 mt-1">Outstanding invoices</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Total Payable</p>
          <p className="text-2xl font-semibold mt-1">--</p>
          <p className="text-xs text-gray-400 mt-1">Bills to pay</p>
        </div>
        <div className="bg-white rounded-lg border p-4">
          <p className="text-sm text-gray-500">Overdue Invoices</p>
          <p className="text-2xl font-semibold mt-1 text-red-600">--</p>
          <p className="text-xs text-gray-400 mt-1">Requires attention</p>
        </div>
      </div>

      <div className="bg-white rounded-lg border p-4">
        <div className="flex items-center gap-2 mb-1">
          <DollarSign className="h-4 w-4 text-gray-400" />
          <h2 className="font-medium">Recent Transactions</h2>
        </div>
        <p className="text-sm text-gray-400 py-6 text-center">No recent transactions</p>
      </div>
    </div>
  )
}
