import React, { useState } from 'react';
import axios from 'axios';

const StockSelector = ({ onSelect }) => {
  const [searchInput, setSearchInput] = useState('');
  const [stocks, setStocks] = useState([]);
  const [filters, setFilters] = useState({
    index: null,
    sector: null,
  });

  const API_URL = 'http://localhost:8000/api';

  const handleSearch = async () => {
    try {
      const params = {};
      if (filters.index) params.index = filters.index;
      if (filters.sector) params.sector = filters.sector;
      if (searchInput) params.search = searchInput;

      const response = await axios.get(`${API_URL}/stocks`, { params });
      setStocks(response.data);
    } catch (error) {
      console.error('Error searching stocks:', error);
    }
  };

  const handleFilterChange = (filterName, value) => {
    setFilters({ ...filters, [filterName]: value });
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-3 gap-4">
        <input
          type="text"
          placeholder="Search ticker or company name..."
          value={searchInput}
          onChange={(e) => setSearchInput(e.target.value)}
          className="px-3 py-2 border border-gray-300 rounded-md"
        />

        <select
          value={filters.index || ''}
          onChange={(e) => handleFilterChange('index', e.target.value || null)}
          className="px-3 py-2 border border-gray-300 rounded-md"
        >
          <option value="">All Indices</option>
          <option value="SP500">S&P 500</option>
          <option value="STOXX600">STOXX 600</option>
        </select>

        <button
          onClick={handleSearch}
          className="px-4 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600"
        >
          Search
        </button>
      </div>

      {stocks.length > 0 && (
        <div className="mt-4 max-h-96 overflow-y-auto border rounded-md">
          {stocks.map(stock => (
            <div
              key={stock.ticker}
              className="p-3 border-b hover:bg-gray-50 cursor-pointer flex justify-between items-center"
              onClick={() => onSelect(stock)}
            >
              <div>
                <p className="font-semibold">{stock.ticker}</p>
                <p className="text-sm text-gray-600">{stock.name}</p>
              </div>
              <button className="px-2 py-1 bg-green-500 text-white rounded text-sm hover:bg-green-600">
                + Add
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default StockSelector;
