/**
 * useMoodPlayer — Custom hook implementing the 3-video prefetch buffer (FR-04).
 * Watches currentIndex and pre-fetches the next 3 movie trailers in the background
 * so the user never sees a loading screen between swipes.
 */
import { useState, useEffect, useCallback } from 'react'
import client from '../api/client'

export function useMoodPlayer(initialMovies) {
  const [movies, setMovies] = useState(initialMovies || [])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [prefetchedIds, setPrefetchedIds] = useState(new Set())
  const [isLoadingMore, setIsLoadingMore] = useState(false)

  // Prefetch next 3 movies whenever the index changes
  useEffect(() => {
    if (!movies.length) return

    const nextMovies = movies.slice(currentIndex + 1, currentIndex + 4)
    const idsToFetch = nextMovies
      .map(m => m.tmdb_id)
      .filter(id => !prefetchedIds.has(id))

    if (idsToFetch.length === 0) return

    // Background prefetch — user never sees this
    const ids = idsToFetch.join(',')
    client.get(`/movies/prefetch?ids=${ids}`)
      .then(res => {
        setPrefetchedIds(prev => {
          const next = new Set(prev)
          idsToFetch.forEach(id => next.add(id))
          return next
        })
        // Merge any updated data (e.g. trailer_url) back into movies
        setMovies(prev => {
          const updated = [...prev]
          res.data.forEach(fetched => {
            const idx = updated.findIndex(m => m.tmdb_id === fetched.tmdb_id)
            if (idx !== -1) updated[idx] = { ...updated[idx], ...fetched }
          })
          return updated
        })
      })
      .catch(() => {}) // Silent fail — prefetch is best-effort
  }, [currentIndex, movies.length])

  const goNext = useCallback(() => {
    setCurrentIndex(prev => Math.min(prev + 1, movies.length - 1))
  }, [movies.length])

  const goPrev = useCallback(() => {
    setCurrentIndex(prev => Math.max(prev - 1, 0))
  }, [])

  const currentMovie = movies[currentIndex] || null

  return {
    movies, currentIndex, currentMovie,
    goNext, goPrev, isLoadingMore,
    isFirst: currentIndex === 0,
    isLast: currentIndex === movies.length - 1,
    progress: movies.length ? ((currentIndex + 1) / movies.length) * 100 : 0,
  }
}
