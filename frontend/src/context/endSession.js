// Clear UI state synchronously. Revocation is best-effort and must not block navigation.
export async function endSession({ token, refreshToken, clearLocal, revoke }) {
  clearLocal()
  if (!token || !refreshToken) return false
  try {
    await revoke(refreshToken, token)
    return true
  } catch {
    return false
  }
}
