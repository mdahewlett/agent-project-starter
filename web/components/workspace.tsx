'use client'

import { useState } from 'react'
import { useGetHealth } from '@/lib/api/generated/health/health'
import { useWorkspaceStore } from '@/stores/workspace-store'

export function Workspace() {
  const compact = useWorkspaceStore((state) => state.compact)
  const toggleCompact = useWorkspaceStore((state) => state.toggleCompact)
  const [enabled, setEnabled] = useState(false)
  const { data, error, isLoading, mutate } = useGetHealth({
    swr: { enabled, shouldRetryOnError: false, revalidateOnFocus: false },
  })
  const connected = data?.status === 200 && data.data.status === 'ok'
  let connectionMessage = 'Ready when you are.'
  if (isLoading) connectionMessage = 'Checking connection…'
  if (connected) connectionMessage = 'Connected. You’re ready to go.'
  if (error)
    connectionMessage = 'Connection unavailable. Try again in a moment.'

  function checkConnection() {
    if (enabled) {
      void mutate()
      return
    }
    setEnabled(true)
  }

  return (
    <main className="workspace" data-compact={compact}>
      <header className="flex items-center justify-between gap-4">
        <span className="text-sm font-semibold tracking-tight">
          Your workspace
        </span>
        <button
          type="button"
          className="secondary-button"
          aria-pressed={compact}
          onClick={toggleCompact}
        >
          Compact view
        </button>
      </header>
      <section className="welcome" aria-labelledby="welcome-title">
        <p className="eyebrow">A fresh start</p>
        <h1 id="welcome-title">Make room for your next idea.</h1>
        <p className="description">
          Start small. Shape something useful. Make it your own.
        </p>
        <div className="connection-card">
          <div>
            <h2>Everything starts here</h2>
            <p role={error ? 'alert' : 'status'} aria-live="polite">
              {connectionMessage}
            </p>
          </div>
          <button
            type="button"
            className="primary-button"
            onClick={checkConnection}
            disabled={isLoading}
          >
            Check connection
          </button>
        </div>
      </section>
      <footer>One thoughtful step at a time.</footer>
    </main>
  )
}
