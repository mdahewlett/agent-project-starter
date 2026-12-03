import { afterEach, describe, expect, it, vi } from 'vitest'
import { ApiError, customFetch } from './client'

type ApiResponse<T> = { data: T; status: number; headers: Headers }

afterEach(() => vi.unstubAllGlobals())

describe('API transport', () => {
  it('passes request options and returns the JSON response envelope', async () => {
    const fetchMock = vi.fn().mockResolvedValue(Response.json({ status: 'ok' }))
    vi.stubGlobal('fetch', fetchMock)
    const signal = new AbortController().signal
    const result = await customFetch<ApiResponse<{ status: string }>>(
      '/api/health',
      { signal, headers: { Accept: 'application/json' } }
    )
    expect(fetchMock).toHaveBeenCalledWith('/api/health', {
      signal,
      headers: { Accept: 'application/json' },
    })
    expect(result.data).toEqual({ status: 'ok' })
    expect(result.status).toBe(200)
    expect(result.headers).toBeInstanceOf(Headers)
  })

  it('returns successful binary responses as blobs', async () => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValue(
          new Response('audio', { headers: { 'content-type': 'audio/wav' } })
        )
    )
    const response = await customFetch<ApiResponse<Blob>>('/api/audio')
    expect(await response.data.text()).toBe('audio')
  })

  it('preserves empty successful responses', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(new Response(null, { status: 204 }))
    )
    await expect(
      customFetch('/api/item', { method: 'DELETE' })
    ).resolves.toMatchObject({ status: 204, data: undefined })
  })

  it('throws a status-bearing API error using the backend message', async () => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValue(
          Response.json({ detail: 'Unavailable' }, { status: 503 })
        )
    )
    await expect(customFetch('/api/health')).rejects.toMatchObject({
      name: 'ApiError',
      status: 503,
      message: 'Unavailable',
      data: { detail: 'Unavailable' },
    })
  })

  it('uses the first validation error and supports problem JSON', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({ detail: [{ msg: 'Name is required' }] }),
          {
            status: 422,
            headers: { 'content-type': 'application/problem+json' },
          }
        )
      )
    )
    await expect(customFetch('/api/item')).rejects.toThrow('Name is required')
  })

  it('allows explicitly tolerated statuses without forwarding transport-only options', async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValue(Response.json({ detail: 'Missing' }, { status: 404 }))
    vi.stubGlobal('fetch', fetchMock)
    await expect(
      customFetch('/api/item', { tolerateStatuses: [404] })
    ).resolves.toMatchObject({ status: 404, data: { detail: 'Missing' } })
    expect(fetchMock).toHaveBeenCalledWith('/api/item', {})
  })

  it('preserves non-JSON failure data without exposing server HTML as the message', async () => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValue(
          new Response('<html>failure</html>', { status: 502 })
        )
    )
    await expect(customFetch('/api/item')).rejects.toMatchObject({
      status: 502,
      data: '<html>failure</html>',
      message: 'Request failed (502)',
    })
  })

  it('reports invalid JSON with the HTTP status', async () => {
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValue(
          new Response('{', { headers: { 'content-type': 'application/json' } })
        )
    )
    await expect(customFetch('/api/health')).rejects.toBeInstanceOf(ApiError)
  })

  it('preserves network failures', async () => {
    const error = new TypeError('Network unavailable')
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(error))
    await expect(customFetch('/api/health')).rejects.toBe(error)
  })
})
