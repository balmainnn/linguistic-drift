import { useCallback, useEffect, useState } from 'react'

export function useApi<T>(loader: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null)
  const [loading, setLoading] = useState(true)
  const [slow, setSlow] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [attempt, setAttempt] = useState(0)

  const retry = useCallback(() => {
    setAttempt((n) => n + 1)
  }, [])

  useEffect(() => {
    let active = true
    setLoading(true)
    setSlow(false)
    setError(null)

    const timer = window.setTimeout(() => {
      if (active) setSlow(true)
    }, 8000)

    loader()
      .then((res) => {
        if (active) setData(res)
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : 'Request failed')
      })
      .finally(() => {
        window.clearTimeout(timer)
        if (active) {
          setLoading(false)
          setSlow(false)
        }
      })

    return () => {
      active = false
      window.clearTimeout(timer)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, attempt])

  return { data, loading, slow, error, retry }
}
