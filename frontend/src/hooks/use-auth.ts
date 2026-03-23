'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { api } from '@/lib/api'
import type { User } from '@/types'

export function useAuth() {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const router = useRouter()

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      setLoading(false)
      router.push('/login')
      return
    }
    api
      .get<User>('/auth/me')
      .then(setUser)
      .catch(() => {
        localStorage.removeItem('access_token')
        router.push('/login')
      })
      .finally(() => setLoading(false))
  }, [router])

  return { user, loading }
}
