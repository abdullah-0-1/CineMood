/**
 * PreferencesContext — global store for the current user's liked & watchlisted movie IDs.
 *
 * Fetches /preferences/ once on mount and makes the Sets available to any component.
 * MovieCard reads from here to show the correct initial heart/bookmark state.
 * Every toggle updates this context optimistically so all cards stay in sync.
 */
import { createContext, useContext, useState, useEffect, useCallback } from 'react'
import client from '../api/client'
import { useAuth } from './AuthContext'

const PreferencesContext = createContext({
  likedIds: new Set(),
  watchlistIds: new Set(),
  toggleLike: async () => {},
  toggleWatchlist: async () => {},
  isReady: false,
})

export function PreferencesProvider({ children }) {
  const { isAuthenticated } = useAuth()
  const [likedIds, setLikedIds]         = useState(new Set())
  const [watchlistIds, setWatchlistIds] = useState(new Set())
  const [isReady, setIsReady]           = useState(false)

  useEffect(() => {
    if (!isAuthenticated) {
      setLikedIds(new Set())
      setWatchlistIds(new Set())
      setIsReady(true)
      return
    }

    setIsReady(false)
    // Load all preferences when authenticated
    client.get('/preferences/')
      .then(res => {
        const data = res.data
        // API returns enriched movie objects: { likes: [{tmdb_id, title, ...}], watchlist: [...] }
        setLikedIds(new Set((data.likes || []).map(m => Number(m.tmdb_id))))
        setWatchlistIds(new Set((data.watchlist || []).map(m => Number(m.tmdb_id))))
      })
      .catch(() => {})
      .finally(() => setIsReady(true))
  }, [isAuthenticated])

  const toggleLike = useCallback(async (tmdbId) => {
    const id = Number(tmdbId)
    // Optimistic update
    setLikedIds(prev => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
    try {
      await client.post(`/preferences/like/${id}`)
    } catch {
      // Revert on failure
      setLikedIds(prev => {
        const next = new Set(prev)
        if (next.has(id)) next.delete(id)
        else next.add(id)
        return next
      })
    }
  }, [])

  const toggleWatchlist = useCallback(async (tmdbId) => {
    const id = Number(tmdbId)
    setWatchlistIds(prev => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
    try {
      await client.post(`/preferences/watchlist/${id}`)
    } catch {
      setWatchlistIds(prev => {
        const next = new Set(prev)
        if (next.has(id)) next.delete(id)
        else next.add(id)
        return next
      })
    }
  }, [])

  return (
    <PreferencesContext.Provider value={{ likedIds, watchlistIds, toggleLike, toggleWatchlist, isReady }}>
      {children}
    </PreferencesContext.Provider>
  )
}

export function usePreferences() {
  return useContext(PreferencesContext)
}
