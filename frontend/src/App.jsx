import React from 'react'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { ProtectedRoute } from './components/ProtectedRoute'
import { AuthProvider } from './hooks/useAuth'
import { AnalyzeJobPage } from './pages/AnalyzeJobPage'
import { LoginPage, RegisterPage } from './pages/AuthPages'
import { CompanyVerificationPage } from './pages/CompanyVerificationPage'
import { DashboardPage } from './pages/DashboardPage'
import { EmailAnalysisPage } from './pages/EmailAnalysisPage'
import { HistoryPage } from './pages/HistoryPage'
import { LandingPage } from './pages/LandingPage'
import { ReportsPage } from './pages/ReportsPage'
import { SettingsPage } from './pages/SettingsPage'
import { UrlScannerPage } from './pages/UrlScannerPage'

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <DashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/analyze-job"
            element={
              <ProtectedRoute>
                <AnalyzeJobPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/email-analysis"
            element={
              <ProtectedRoute>
                <EmailAnalysisPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/url-scanner"
            element={
              <ProtectedRoute>
                <UrlScannerPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/company-verification"
            element={
              <ProtectedRoute>
                <CompanyVerificationPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/history"
            element={
              <ProtectedRoute>
                <HistoryPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/reports"
            element={
              <ProtectedRoute>
                <ReportsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/reports/:analysisId"
            element={
              <ProtectedRoute>
                <ReportsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/settings"
            element={
              <ProtectedRoute>
                <SettingsPage />
              </ProtectedRoute>
            }
          />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}

export default App
