export class ApiError extends Error {
  constructor(
    public readonly status: number,
    public readonly data: unknown,
    message: string
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

export interface CustomFetchOptions extends RequestInit {
  tolerateStatuses?: readonly number[]
}

export async function customFetch<T>(
  url: string,
  options: CustomFetchOptions = {}
): Promise<T> {
  const { tolerateStatuses, ...requestOptions } = options
  const response = await fetch(url, requestOptions)
  const isJson = /\bapplication\/(?:[\w.-]+\+)?json\b/i.test(
    response.headers.get('content-type') ?? ''
  )
  let data: unknown

  if (response.status === 204 || response.status === 205) {
    data = undefined
  } else if (isJson) {
    const text = await response.text()
    try {
      data = text ? JSON.parse(text) : undefined
    } catch {
      throw new ApiError(
        response.status,
        text,
        'The server returned invalid JSON'
      )
    }
  } else {
    data = response.ok ? await response.blob() : await response.text()
  }

  if (!response.ok && !tolerateStatuses?.includes(response.status)) {
    throw new ApiError(
      response.status,
      data,
      responseMessage(data, response.status)
    )
  }

  return { data, status: response.status, headers: response.headers } as T
}

function responseMessage(data: unknown, status: number): string {
  if (data && typeof data === 'object' && 'detail' in data) {
    if (typeof data.detail === 'string') return data.detail
    if (Array.isArray(data.detail)) {
      const first: unknown = data.detail[0]
      if (
        first &&
        typeof first === 'object' &&
        'msg' in first &&
        typeof first.msg === 'string'
      ) {
        return first.msg
      }
    }
  }
  return `Request failed (${status})`
}
