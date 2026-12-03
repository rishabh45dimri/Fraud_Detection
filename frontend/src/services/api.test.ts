import { describe, expect, it } from 'vitest'
import { getErrorMessage } from './api'

describe('getErrorMessage', () => {
  it('returns a useful fallback for unknown errors', () => {
    expect(getErrorMessage('bad')).toBe('An unexpected error occurred.')
  })
})
