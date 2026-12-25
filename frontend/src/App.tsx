import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { AuthProvider } from './context/AuthContext';
import { DashboardLayout } from './components/DashboardLayout';
import { ProtectedRoute } from './components/ProtectedRoute';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { TextDetection } from './pages/TextDetection';
import { ImageDetection } from './pages/ImageDetection';
import { AudioDetection } from './pages/AudioDetection';
import { VideoDetection } from './pages/VideoDetection';
import { MultimodalAnalysis } from './pages/MultimodalAnalysis';
import { History } from './pages/History';
import { Reports } from './pages/Reports';
import { Settings } from './pages/Settings';
import { About } from './pages/About';

export const App: React.FC = () => {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
          {/* Auth Route: First screen user sees */}
          <Route path="/login" element={<Login />} />

          {/* Protected Dashboard & App Routes */}
          <Route
            element={
              <ProtectedRoute>
                <DashboardLayout />
              </ProtectedRoute>
            }
          >
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/detect/text" element={<TextDetection />} />
            <Route path="/detect/image" element={<ImageDetection />} />
            <Route path="/detect/audio" element={<AudioDetection />} />
            <Route path="/detect/video" element={<VideoDetection />} />
            <Route path="/analysis/multimodal" element={<MultimodalAnalysis />} />
            <Route path="/history" element={<History />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/about" element={<About />} />
          </Route>

          {/* Redirect roots & unmatched routes to /login */}
          <Route path="/" element={<Navigate to="/login" replace />} />
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
};

export default App;
