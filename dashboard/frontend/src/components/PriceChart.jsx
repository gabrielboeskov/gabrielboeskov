import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const PriceChart = ({ ticker, prices, technicals }) => {
  const [showTechnicals, setShowTechnicals] = React.useState({
    ma20: true,
    ma50: false,
    ma200: false,
    bollinger: false,
  });

  // Merge price and technical data
  const chartData = prices.map((price, idx) => {
    const technical = technicals[idx] || {};
    return {
      date: price.date,
      close: price.close,
      high: price.high,
      low: price.low,
      volume: price.volume,
      sma_20: technical.sma_20,
      sma_50: technical.sma_50,
      sma_200: technical.sma_200,
      bb_upper: technical.bb_upper,
      bb_lower: technical.bb_lower,
    };
  });

  return (
    <div className="mt-4 space-y-4">
      <div className="flex gap-2">
        <label className="flex items-center">
          <input
            type="checkbox"
            checked={showTechnicals.ma20}
            onChange={(e) => setShowTechnicals({ ...showTechnicals, ma20: e.target.checked })}
          />
          <span className="ml-2 text-sm">SMA 20</span>
        </label>
        <label className="flex items-center">
          <input
            type="checkbox"
            checked={showTechnicals.ma50}
            onChange={(e) => setShowTechnicals({ ...showTechnicals, ma50: e.target.checked })}
          />
          <span className="ml-2 text-sm">SMA 50</span>
        </label>
        <label className="flex items-center">
          <input
            type="checkbox"
            checked={showTechnicals.ma200}
            onChange={(e) => setShowTechnicals({ ...showTechnicals, ma200: e.target.checked })}
          />
          <span className="ml-2 text-sm">SMA 200</span>
        </label>
        <label className="flex items-center">
          <input
            type="checkbox"
            checked={showTechnicals.bollinger}
            onChange={(e) => setShowTechnicals({ ...showTechnicals, bollinger: e.target.checked })}
          />
          <span className="ml-2 text-sm">Bollinger Bands</span>
        </label>
      </div>

      <ResponsiveContainer width="100%" height={400}>
        <LineChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="close" stroke="#8884d8" name={`${ticker} Price`} />
          {showTechnicals.ma20 && <Line type="monotone" dataKey="sma_20" stroke="#82ca9d" name="SMA 20" />}
          {showTechnicals.ma50 && <Line type="monotone" dataKey="sma_50" stroke="#ffc658" name="SMA 50" />}
          {showTechnicals.ma200 && <Line type="monotone" dataKey="sma_200" stroke="#ff7c7c" name="SMA 200" />}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export default PriceChart;
