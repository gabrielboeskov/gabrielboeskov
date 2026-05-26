import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import DashboardLayout from './components/DashboardLayout';
import DataExplorer from './pages/DataExplorer';
import BacktestPage from './pages/BacktestPage';
import AnalysisPage from './pages/AnalysisPage';
import OverviewPage from './pages/OverviewPage';
import ComparisonPage from './pages/ComparisonPage';

function App() {
  return (
    <Router>
      <DashboardLayout>
        <Routes>
          <Route path="/" element={<OverviewPage />} />
          <Route path="/explorer" element={<DataExplorer />} />
          <Route path="/analysis" element={<AnalysisPage />} />
          <Route path="/backtest" element={<BacktestPage />} />
          <Route path="/comparison" element={<ComparisonPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </DashboardLayout>
    </Router>
  );
}

export default App;
