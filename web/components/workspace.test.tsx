import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { SWRConfig } from 'swr'
import HomePage from '@/app/page'
import { useWorkspaceStore } from '@/stores/workspace-store'

beforeEach(() => useWorkspaceStore.setState({ compact: false }))
afterEach(() => vi.unstubAllGlobals())

function renderWorkspace() {
  return render(
    <SWRConfig value={{ provider: () => new Map(), dedupingInterval: 0 }}>
      <HomePage />
    </SWRConfig>
  )
}

describe('workspace', () => {
  it('starts without an unsolicited network request and changes the view preference', async () => {
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    renderWorkspace()
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent(
      'Make room for your next idea.'
    )
    expect(fetchMock).not.toHaveBeenCalled()
    const compact = screen.getByRole('button', { name: 'Compact view' })
    await userEvent.click(compact)
    expect(compact).toHaveAttribute('aria-pressed', 'true')
    await userEvent.click(compact)
    expect(compact).toHaveAttribute('aria-pressed', 'false')
  })

  it('checks the generated health endpoint on request and reports success', async () => {
    const fetchMock = vi.fn().mockResolvedValue(Response.json({ status: 'ok' }))
    vi.stubGlobal('fetch', fetchMock)
    renderWorkspace()
    await userEvent.click(
      screen.getByRole('button', { name: 'Check connection' })
    )
    expect(
      await screen.findByText('Connected. You’re ready to go.')
    ).toHaveAttribute('role', 'status')
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/health',
      expect.objectContaining({ method: 'GET' })
    )
  })

  it('reports failure and can retry after the service recovers', async () => {
    const fetchMock = vi
      .fn()
      .mockRejectedValueOnce(new TypeError('Offline'))
      .mockResolvedValue(Response.json({ status: 'ok' }))
    vi.stubGlobal('fetch', fetchMock)
    renderWorkspace()
    await userEvent.click(
      screen.getByRole('button', { name: 'Check connection' })
    )
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Connection unavailable'
    )
    await userEvent.click(
      screen.getByRole('button', { name: 'Check connection' })
    )
    expect(
      await screen.findByText('Connected. You’re ready to go.')
    ).toHaveAttribute('role', 'status')
    expect(fetchMock).toHaveBeenCalledTimes(2)
  })
})
