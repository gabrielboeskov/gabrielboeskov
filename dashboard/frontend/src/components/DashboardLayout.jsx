import React from 'react';

const DashboardLayout = ({ children }) => {
  return (
    <div className="flex h-screen bg-gray-100">
      {/* Sidebar */}
      <nav className="w-64 bg-gray-900 text-white overflow-y-auto">
        <div className="p-6">
          <h1 className="text-2xl font-bold mb-8">Stock Dashboard</h1>
          <ul className="space-y-4">
            <li>
              <a href="/" className="hover:text-blue-400">📊 Overview</a>
            </li>
            <li>
              <a href="/explorer" className="hover:text-blue-400">🔍 Data Explorer</a>
            </li>
            <li>
              <a href="/analysis" className="hover:text-blue-400">📈 Analysis</a>
            </li>
            <li>
              <a href="/backtest" className="hover:text-blue-400">🧪 Backtesting</a>
            </li>
            <li>
              <a href="/comparison" className="hover:text-blue-400">⚖️ Compare</a>
            </li>
          </ul>
        </div>
      </nav>

      {/* Main Content */}
      <div className="flex-1 overflow-auto">
        <header className="bg-white shadow">
          <div className="px-6 py-4">
            <h2 className="text-xl font-semibold text-gray-800">Stock Market Dashboard</h2>
          </div>
        </header>
        <main className="p-6">
          {children}
        </main>
      </div>
    </div>
  );
};

export default DashboardLayout;
