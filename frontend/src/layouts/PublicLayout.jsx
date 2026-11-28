import React from 'react';
import { Outlet, Link } from 'react-router-dom';
import { Sparkles, LayoutDashboard, Send, Search } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const PublicLayout = () => {
  const { isAuthenticated, user } = useAuth();

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Top Header */}
      <header className="bg-[#0B132B] text-white border-b border-slate-800 px-6 py-3.5 sticky top-0 z-30 shadow-md">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <Link to="/portal" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-purple-600 to-indigo-500 flex items-center justify-center shadow-md shadow-indigo-500/20">
              <Sparkles className="w-4 h-4 text-white" />
            </div>
            <span className="font-extrabold text-base tracking-tight text-white">InsightAI</span>
            <span className="text-[11px] text-slate-400 font-medium hidden sm:inline">| Customer Experience Portal</span>
          </Link>

          <div className="flex items-center gap-3">
            <Link
              to="/portal"
              className="text-xs font-semibold text-slate-300 hover:text-white px-2.5 py-1.5 transition-colors hidden sm:inline"
            >
              Submit Feedback
            </Link>
            <Link
              to="/track"
              className="text-xs font-semibold text-slate-300 hover:text-white px-2.5 py-1.5 transition-colors hidden sm:inline"
            >
              Track Ticket
            </Link>

            {isAuthenticated ? (
              <Link
                to="/admin"
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold transition-all shadow-sm"
              >
                <LayoutDashboard className="w-3.5 h-3.5" />
                <span>Dashboard ({user?.role})</span>
              </Link>
            ) : (
              <Link
                to="/login"
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-white text-xs font-bold transition-all border border-slate-700"
              >
                <span>Staff Sign In</span>
              </Link>
            )}
          </div>
        </div>
      </header>

      {/* Main Public Body */}
      <main className="flex-1">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-6 text-center text-xs text-slate-500">
        <div className="max-w-6xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3">
          <span>InsightAI – Advanced AI-Powered Feedback Management System</span>
          <div className="flex gap-4">
            <Link to="/portal" className="hover:text-indigo-600">Portal</Link>
            <Link to="/track" className="hover:text-indigo-600">Tracking</Link>
            <Link to="/login" className="hover:text-indigo-600">Admin Login</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};
