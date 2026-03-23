import Link from 'next/link'

interface MetricCardProps {
  title: string
  value: string | number
  subtitle?: string
  href?: string
  trend?: string
}

export function MetricCard({ title, value, subtitle, href, trend }: MetricCardProps) {
  const content = (
    <div className="bg-white rounded-lg border p-4 hover:shadow-sm transition-shadow">
      <p className="text-sm text-gray-500">{title}</p>
      <p className="text-2xl font-semibold mt-1">{value}</p>
      {subtitle && <p className="text-xs text-gray-400 mt-1">{subtitle}</p>}
      {trend && <p className="text-xs text-green-600 mt-1">{trend}</p>}
    </div>
  )
  return href ? <Link href={href}>{content}</Link> : content
}
