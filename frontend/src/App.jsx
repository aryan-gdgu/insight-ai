import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import { AdminLayout } from './layouts/AdminLayout';
import { PublicLayout } from './layouts/PublicLayout';
import { AdminDashboard } from './pages/AdminDashboard';
import { FeedbackManagement } from './pages/FeedbackManagement';
import { AIInsights } from './pages/AIInsights';
import { CustomerPortal } from './pages/CustomerPortal';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';

// Protected Route Component
const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, isAuthenticated, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <div className="flex flex-col items-center gap-3">
          <div className="w-8 h-8 border-3 border-indigo-600 border-t-transparent rounded-full animate-spin"></div>
          <span className="text-xs font-bold text-slate-500">Checking credentials...</span>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user?.role)) {
    return <Navigate to="/portal" replace />;
  }

  return children;
};

export const App = () => {
  return (
    <Routes>
      {/* Public Customer Portal & Tracking Routes */}
      <Route element={<PublicLayout />}>
        <Route path="/portal" element={<CustomerPortal />} />
        <Route path="/track" element={<CustomerPortal />} />
      </Route>

      {/* Authentication Routes */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      {/* Protected Admin & Support Operations Routes */}
      <Route
        path="/admin"
        element={
          <ProtectedRoute allowedRoles={['Admin', 'Support Agent']}>
            <AdminLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<AdminDashboard />} />
        <Route path="feedback" element={<FeedbackManagement />} />
        <Route path="insights" element={<AIInsights />} />
      </Route>

      {/* Default Catch-all */}
      <Route path="/" element={<Navigate to="/admin" replace />} />
      <Route path="*" element={<Navigate to="/portal" replace />} />
    </Routes>
  );
};

export default App;
