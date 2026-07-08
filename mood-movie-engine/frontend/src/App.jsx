import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import { PreferencesProvider } from './context/PreferencesContext'
import Landing    from './pages/Landing'
import Login      from './pages/Login'
import Register   from './pages/Register'
import Home       from './pages/Home'
import MovieDetail from './pages/MovieDetail'
import Discover   from './pages/Discover'
import Profile    from './pages/Profile'

/** Redirects unauthenticated users to the landing page */
function PrivateRoute({ children }) {
  const { isAuthenticated } = useAuth()
  return isAuthenticated ? children : <Navigate to="/" replace />
}

/** Redirects already-authenticated users away from auth pages */
function PublicOnlyRoute({ children }) {
  const { isAuthenticated } = useAuth()
  return isAuthenticated ? <Navigate to="/home" replace /> : children
}

export default function App() {
  return (
    <AuthProvider>
      <PreferencesProvider>
        <BrowserRouter>
          <Routes>
            {/* Public */}
            <Route path="/"         element={<PublicOnlyRoute><Landing /></PublicOnlyRoute>} />
            <Route path="/login"    element={<PublicOnlyRoute><Login /></PublicOnlyRoute>} />
            <Route path="/register" element={<PublicOnlyRoute><Register /></PublicOnlyRoute>} />

            {/* Public browsing (no login needed to discover) */}
            <Route path="/discover" element={<Discover />} />

            {/* Protected */}
            <Route path="/home"        element={<PrivateRoute><Home /></PrivateRoute>} />
            <Route path="/movies/:id"  element={<PrivateRoute><MovieDetail /></PrivateRoute>} />
            <Route path="/profile"     element={<PrivateRoute><Profile /></PrivateRoute>} />

            {/* Fallback */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </PreferencesProvider>
    </AuthProvider>
  )
}
