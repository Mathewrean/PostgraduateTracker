import assert from 'node:assert/strict'
import test from 'node:test'
import { endSession } from './endSession.js'

test('clears local state immediately and sends the original session credentials', async () => {
  let cleared = false
  let complete
  const logout = endSession({
    token: 'test-access',
    refreshToken: 'test-refresh',
    clearLocal: () => { cleared = true },
    revoke: (refresh, access) => {
      assert.equal(cleared, true)
      assert.equal(refresh, 'test-refresh')
      assert.equal(access, 'test-access')
      return new Promise((resolve) => { complete = resolve })
    },
  })
  assert.equal(cleared, true)
  complete()
  assert.equal(await logout, true)
})

test('keeps local state cleared when revocation fails offline', async () => {
  let cleared = false
  const result = await endSession({
    token: 'test-access',
    refreshToken: 'test-refresh',
    clearLocal: () => { cleared = true },
    revoke: async () => { throw new Error('offline') },
  })
  assert.equal(cleared, true)
  assert.equal(result, false)
})

test('does not request revocation after a reload has discarded the refresh token', async () => {
  let cleared = false
  let requested = false
  const result = await endSession({
    token: 'test-access',
    refreshToken: null,
    clearLocal: () => { cleared = true },
    revoke: () => { requested = true },
  })
  assert.equal(cleared, true)
  assert.equal(requested, false)
  assert.equal(result, false)
})
