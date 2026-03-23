'use client'

import Link from 'next/link'
import { usePathname, useRouter } from 'next/navigation'
import {
  LayoutDashboard, DollarSign, FolderKanban, Users, Package,
  ShoppingCart, BarChart3, LogOut, ChevronDown
} from 'lucide-react'
import { useState } from 'react'
import { cn } from '@/lib/utils'

const navItems = [
  { href: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  {
    href: '/finance', label: 'Finance', icon: DollarSign,
    children: [
      { href: '/finance/invoices', label: 'Invoices' },
      { href: '/finance/accounts', label: 'Accounts' },
    ]
  },
  {
    href: '/projects', label: 'Projects', icon: FolderKanban,
    children: [
      { href: '/projects', label: 'All Projects' },
      { href: '/projects/tasks', label: 'My Tasks' },
    ]
  },
  {
    href: '/hr', label: 'HR', icon: Users,
    children: [
      { href: '/hr/employees', label: 'Employees' },
      { href: '/hr/leave', label: 'Leave' },
    ]
  },
  {
    href: '/crm', label: 'CRM', icon: BarChart3,
    children: [
      { href: '/crm/contacts', label: 'Contacts' },
      { href: '/crm/deals', label: 'Deals' },
    ]
  },
  { href: '/inventory', label: 'Inventory', icon: Package },
  { href: '/sales', label: 'Sales', icon: ShoppingCart },
]

export function Sidebar() {
  const pathname = usePathname()
  const router = useRouter()
  const [expanded, setExpanded] = useState<string[]>([])

  const toggleExpanded = (href: string) => {
    setExpanded(prev => prev.includes(href) ? prev.filter(h => h !== href) : [...prev, href])
  }

  const signOut = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    router.push('/login')
  }

  return (
    <div className="w-56 bg-white border-r flex flex-col h-full">
      <div className="p-4 border-b">
        <h1 className="font-bold text-lg text-blue-600">ERP</h1>
        <p className="text-xs text-gray-400">AI-First</p>
      </div>
      <nav className="flex-1 overflow-y-auto p-2 space-y-1">
        {navItems.map(item => {
          const Icon = item.icon
          const isActive = pathname === item.href || pathname.startsWith(item.href + '/')
          const isExpanded = expanded.includes(item.href)
          return (
            <div key={item.href}>
              <div
                className={cn(
                  'flex items-center gap-2 px-3 py-2 rounded-md text-sm cursor-pointer hover:bg-gray-100',
                  isActive && 'bg-blue-50 text-blue-700 font-medium'
                )}
                onClick={() => {
                  if (item.children) {
                    toggleExpanded(item.href)
                  } else {
                    router.push(item.href)
                  }
                }}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="flex-1">{item.label}</span>
                {item.children && (
                  <ChevronDown className={cn('h-3 w-3 transition-transform', isExpanded && 'rotate-180')} />
                )}
              </div>
              {item.children && isExpanded && (
                <div className="ml-8 mt-1 space-y-1">
                  {item.children.map(child => (
                    <Link
                      key={child.href}
                      href={child.href}
                      className={cn(
                        'block px-3 py-1.5 rounded text-sm hover:bg-gray-100',
                        pathname === child.href && 'text-blue-600 font-medium'
                      )}
                    >
                      {child.label}
                    </Link>
                  ))}
                </div>
              )}
            </div>
          )
        })}
      </nav>
      <div className="p-2 border-t">
        <button
          onClick={signOut}
          className="flex items-center gap-2 px-3 py-2 rounded-md text-sm w-full hover:bg-gray-100 text-gray-600"
        >
          <LogOut className="h-4 w-4" />
          Sign out
        </button>
      </div>
    </div>
  )
}
