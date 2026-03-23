'use client'

import { useState } from 'react'
import { Send, Loader2 } from 'lucide-react'

interface AiInputProps {
  placeholder?: string
  module?: string
}

export function AiInput({ placeholder = 'Ask anything...', module }: AiInputProps) {
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!query.trim() || loading) return
    setLoading(true)
    setResponse('')
    try {
      const token = localStorage.getItem('access_token')
      const res = await fetch('/api/v1/ai/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({ message: query, module }),
      })
      if (!res.ok) throw new Error('Failed to get AI response')
      const reader = res.body?.getReader()
      const decoder = new TextDecoder()
      let fullResponse = ''
      while (reader) {
        const { done, value } = await reader.read()
        if (done) break
        const chunk = decoder.decode(value)
        const lines = chunk.split('\n').filter(l => l.startsWith('data: '))
        for (const line of lines) {
          const data = line.slice(6)
          if (data !== '[DONE]') {
            fullResponse += data
            setResponse(fullResponse)
          }
        }
      }
    } catch {
      setResponse('Sorry, I could not process that request.')
    } finally {
      setLoading(false)
      setQuery('')
    }
  }

  return (
    <div className="bg-white rounded-lg border p-4">
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={query}
          onChange={e => setQuery(e.target.value)}
          placeholder={placeholder}
          className="flex-1 text-sm border rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="bg-blue-600 text-white rounded-md px-3 py-2 hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
        </button>
      </form>
      {response && (
        <div className="mt-3 p-3 bg-gray-50 rounded text-sm text-gray-700 whitespace-pre-wrap">
          {response}
        </div>
      )}
    </div>
  )
}
