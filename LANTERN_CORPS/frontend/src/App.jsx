import React, { useState } from 'react';
import { Routes, Route } from 'react-router-dom';

import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import ErrorBoundary from './components/ErrorBoundary';

import Home from './pages/Home';
import Dashboard from './pages/Dashboard';
import HotspotDetection from './pages/HotspotDetection';
import PriorityAreas from './pages/PriorityAreas';
import RouteOptimization from './pages/RouteOptimization';
import DataManagement from './pages/DataManagement';
import About from './pages/About';
import NotFound from './pages/NotFound';

import './index.css';
import './styles/dashboard.css';
import './styles/map.css';
import './styles/tables.css';

export default function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const toggleSidebar = () => {
    setSidebarOpen(prev => !prev);
  };

  const closeSidebar = () => {
    setSidebarOpen(false);
  };

  return (
    <div className="app-container">
      {/* Sidebar Navigation */}
      <Sidebar isOpen={sidebarOpen} onClose={closeSidebar} />

      {/* Mobile Backdrop Overlay */}
      <div
        className={`sidebar-overlay ${sidebarOpen ? 'active' : ''}`}
        onClick={closeSidebar}
        aria-hidden="true"
      />

      {/* Main Content Area */}
      <div className="main-wrapper">
        <Navbar onToggleSidebar={toggleSidebar} />

        <main className="content-area">
          <ErrorBoundary>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/hotspots" element={<HotspotDetection />} />
              <Route path="/priority" element={<PriorityAreas />} />
              <Route path="/routing" element={<RouteOptimization />} />
              <Route path="/data" element={<DataManagement />} />
              <Route path="/about" element={<About />} />
              <Route path="*" element={<NotFound />} />
            </Routes>
          </ErrorBoundary>
        </main>
      </div>
    </div>
  );
}
