import React, { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const raw = localStorage.getItem('jobtrap_user')
      return raw ? JSON.parse(raw) : null
    } catch {
      return null
    }
  })
  const [token, setToken] = useState(() => localStorage.getItem('jobtrap_token'))
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('jobtrap_token')))

  useEffect(() => {
    let active = true
    async function verifySession() {
      if (!token) {
        if (active) setLoading(false)
        return
      }
      try {
        const res = await api.get('/api/auth/me')
        if (active) {
          setUser(res.data)
          localStorage.setItem('jobtrap_user', JSON.stringify(res.data))
        }
      } catch {
        if (active) {
          localStorage.removeItem('jobtrap_token')
          localStorage.removeItem('jobtrap_user')
          setToken(null)
          setUser(null)
        }
      } finally {
        if (active) setLoading(false)
      }
    }
    verifySession()
    return () => {
      active = false
    }
  }, [token])

  const setSession = (authData) => {
    localStorage.setItem('jobtrap_token', authData.access_token)
    localStorage.setItem('jobtrap_user', JSON.stringify(authData.user))
    setToken(authData.access_token)
    setUser(authData.user)
  }

  const logout = () => {
    localStorage.removeItem('jobtrap_token')
    localStorage.removeItem('jobtrap_user')
    setToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, isAuthenticated: Boolean(token && user), setSession, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
