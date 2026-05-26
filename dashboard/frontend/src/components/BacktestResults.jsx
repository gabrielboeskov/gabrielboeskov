import React from 'react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const BacktestResults = ({ results }) => {
  const metrics = results.metrics;
  const equityCurve = results.equity_curve;
  const trades = results.trades;

  const metricCard = (label, value, isPercent = false, isNegativeBad = false) => {
    const valueStr = typeof value === 'number' ? (isPercent ? `${(value * 100).toFixed(2)}%` : value.toFixed(2)) : 'N/A';
    const isNegative = typeof value === 'number' && value < 0;
    const color = isNegativeBad && isNegative ? 'text-red-600' : isNegative ? 'text-red-600' : 'text-green-600';

    return (
      <div className="bg-gray-50 p-4 rounded">
        <p className="text-sm text-gray-600">{label}</p>
        <p className={`text-xl font-bold ${color}`}>{valueStr}</p>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Performance Metrics</h2>

        <div className="grid grid-cols-4 gap-4 mb-6">
          {metricCard('Total Return', metrics.total_return, true)}
          {metricCard('Annual Return', metrics.annual_return, true)}
          {metricCard('Sharpe Ratio', metrics.sharpe_ratio)}
          {metricCard('Max Drawdown', metrics.max_drawdown, true, true)}
        </div>

        <div className="grid grid-cols-4 gap-4 mb-6">
          {metricCard('Win Rate', metrics.win_rate, true)}
          {metricCard('Profit Factor', metrics.profit_factor)}
          {metricCard('Total Trades', metrics.total_trades)}
          {metricCard('Winning Trades', metrics.winning_trades)}
        </div>

        <div className="grid grid-cols-4 gap-4">
          {metricCard('Avg Win', metrics.avg_win)}
          {metricCard('Avg Loss', metrics.avg_loss)}
          {metricCard('Largest Win', metrics.largest_win)}
          {metricCard('Largest Loss', metrics.largest_loss)}
        </div>
      </div>

      {/* Equity Curve */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">Equity Curve</h2>
        <ResponsiveContainer width="100%" height={400}>
          <LineChart data={equityCurve} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip formatter={(value) => value.toFixed(2)} />
            <Line
              type="monotone"
              dataKey="value"
              stroke="#8884d8"
              dot={false}
              name="Portfolio Value"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Trades Table */}
      {trades.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">Trade History</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left">Entry Date</th>
                  <th className="px-4 py-2 text-left">Entry Price</th>
                  <th className="px-4 py-2 text-left">Exit Date</th>
                  <th className="px-4 py-2 text-left">Exit Price</th>
                  <th className="px-4 py-2 text-left">Qty</th>
                  <th className="px-4 py-2 text-right">P&L</th>
                  <th className="px-4 py-2 text-right">P&L %</th>
                  <th className="px-4 py-2 text-left">Status</th>
                </tr>
              </thead>
              <tbody>
                {trades.map((trade, idx) => (
                  <tr key={idx} className="border-b hover:bg-gray-50">
                    <td className="px-4 py-2">{trade.entry_date}</td>
                    <td className="px-4 py-2">${trade.entry_price.toFixed(2)}</td>
                    <td className="px-4 py-2">{trade.exit_date || '-'}</td>
                    <td className="px-4 py-2">{trade.exit_price ? `$${trade.exit_price.toFixed(2)}` : '-'}</td>
                    <td className="px-4 py-2">{trade.quantity.toFixed(2)}</td>
                    <td className={`px-4 py-2 text-right font-semibold ${trade.pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      ${trade.pnl?.toFixed(2) || '-'}
                    </td>
                    <td className={`px-4 py-2 text-right font-semibold ${trade.pnl_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {trade.pnl_percent?.toFixed(2)}%
                    </td>
                    <td className="px-4 py-2">
                      <span className={`px-2 py-1 rounded text-xs font-semibold ${trade.status === 'closed' ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'}`}>
                        {trade.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default BacktestResults;
