import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import CosmicBackground from './components/CosmicBackground';
import ProtectedRoute from './components/ProtectedRoute';

import LandingPage from './pages/LandingPage';
import { ForgotPasswordPage, LoginPage, RegisterPage, ResetPasswordPage } from './pages/AuthPages';
import DashboardLayout from './layouts/DashboardLayout';
import DashboardHome from './pages/DashboardHome';
import AIAstrologerPage from './pages/AIAstrologerPage';
import MyKundliPage from './pages/MyKundliPage';
import HoroscopePage from './pages/HoroscopePage';
import KundliMatchingPage from './pages/KundliMatchingPage';
import PanchangPage from './pages/PanchangPage';
import DashaAnalysisPage from './pages/DashaAnalysisPage';
import TopicAstrologyPage from './pages/TopicAstrologyPage';
import RemediesPage from './pages/RemediesPage';
import ChatHistoryPage from './pages/ChatHistoryPage';
import ProfilePage from './pages/ProfilePage';
import SettingsPage from './pages/SettingsPage';
import ShubhMuhuratPage from './pages/ShubhMuhuratPage';
import NumerologyPage from './pages/NumerologyPage';
import PalmistryPage from './pages/PalmistryPage';
import LearningCentrePage from './pages/LearningCentrePage';
import PersonalCalendarPage from './pages/PersonalCalendarPage';
import VoiceConsultationPage from './pages/VoiceConsultationPage';
import ReportsPage from './pages/ReportsPage';

import AdminLayout from './admin/AdminLayout';
import AdminDashboardPage from './admin/AdminDashboardPage';
import AdminUsersPage from './admin/AdminUsersPage';
import AdminActivityPage from './admin/AdminActivityPage';
import AdminAnalyticsPage from './admin/AdminAnalyticsPage';
import AdminManagementPage from './admin/AdminManagementPage';
import AdminSettingsPage from './admin/AdminSettingsPage';

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <CosmicBackground />
          <Routes>
            {/* Public Routes */}
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/reset-password" element={<ResetPasswordPage />} />

            {/* User Dashboard Routes */}
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute allowedRoles={['USER', 'ADMIN', 'SUPER_ADMIN']}>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<DashboardHome />} />
              <Route path="ai-astrologer" element={<AIAstrologerPage />} />
              <Route path="kundli" element={<MyKundliPage />} />
              <Route path="horoscope" element={<HoroscopePage />} />
              <Route path="matching" element={<KundliMatchingPage />} />
              <Route path="panchang" element={<PanchangPage />} />
              <Route path="dasha" element={<DashaAnalysisPage />} />
              <Route path="career" element={<TopicAstrologyPage topic="career" />} />
              <Route path="marriage" element={<TopicAstrologyPage topic="marriage" />} />
              <Route path="love" element={<TopicAstrologyPage topic="love" />} />
              <Route path="finance" element={<TopicAstrologyPage topic="finance" />} />
              <Route path="muhurat" element={<ShubhMuhuratPage />} />
              <Route path="numerology" element={<NumerologyPage />} />
              <Route path="palmistry" element={<PalmistryPage />} />
              <Route path="learning" element={<LearningCentrePage />} />
              <Route path="calendar" element={<PersonalCalendarPage />} />
              <Route path="voice" element={<VoiceConsultationPage />} />
              <Route path="reports" element={<ReportsPage />} />
              <Route path="remedies" element={<RemediesPage />} />
              <Route path="history" element={<ChatHistoryPage />} />
              <Route path="profile" element={<ProfilePage />} />
              <Route path="settings" element={<SettingsPage />} />
            </Route>

            {/* Admin Panel Routes */}
            <Route
              path="/admin"
              element={
                <ProtectedRoute allowedRoles={['ADMIN', 'SUPER_ADMIN']}>
                  <AdminLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<AdminDashboardPage />} />
              <Route path="users" element={<AdminUsersPage />} />
              <Route path="activity" element={<AdminActivityPage />} />
              <Route path="analytics" element={<AdminAnalyticsPage />} />
              <Route
                path="admins"
                element={
                  <ProtectedRoute allowedRoles={['SUPER_ADMIN']}>
                    <AdminManagementPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="settings"
                element={
                  <ProtectedRoute allowedRoles={['SUPER_ADMIN']}>
                    <AdminSettingsPage />
                  </ProtectedRoute>
                }
              />
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}
