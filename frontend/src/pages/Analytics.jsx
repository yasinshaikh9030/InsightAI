import React, { useState, useEffect } from 'react';
import UploadCSV from '../components/UploadCSV';
import { Database, FileSpreadsheet, RefreshCw, BarChart2, Layers, Trash2 } from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';

function Analytics() {
  const [tables, setTables] = useState([]);
  const [selectedTable, setSelectedTable] = useState("");
  const [tableProfile, setTableProfile] = useState(null);
  const [initialLoading, setInitialLoading] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchTables = async () => {
    setInitialLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/api/csv/tables`);
      const tblList = response.data || [];
      setTables(tblList);
      if (tblList.length > 0) {
        // Default to first table if none selected or if selected table no longer exists
        const toSelect = selectedTable && tblList.includes(selectedTable) ? selectedTable : tblList[0];
        handleSelectTable(toSelect);
      } else {
        setSelectedTable("");
        setTableProfile(null);
      }
    } catch (err) {
      console.error("Failed to load tables:", err);
      setTables([]);
    } finally {
      setInitialLoading(false);
    }
  };

  useEffect(() => {
    fetchTables();
  }, []);

  const handleSelectTable = async (tableName) => {
    if (!tableName) return;
    setSelectedTable(tableName);
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(`${API_BASE_URL}/api/csv/tables/${encodeURIComponent(tableName)}`);
      setTableProfile(response.data);
    } catch (err) {
      setError(`Failed to retrieve profile for table ${tableName}.`);
      setTableProfile(null);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteTable = async (tableName) => {
    if (!window.confirm(`Delete "${tableName}" from the database? Evaluation source copies will be kept.`)) {
      return;
    }
    try {
      setLoading(true);
      await axios.delete(`${API_BASE_URL}/api/csv/tables/${encodeURIComponent(tableName)}`);
      const updatedTables = tables.filter(t => t !== tableName);
      setTables(updatedTables);
      if (updatedTables.length > 0) {
        handleSelectTable(updatedTables[0]);
      } else {
        setSelectedTable("");
        setTableProfile(null);
      }
    } catch (err) {
      setError(`Failed to delete table ${tableName}.`);
    } finally {
      setLoading(false);
    }
  };

  const handleUploadSuccess = (profile) => {
    fetchTables();
    setSelectedTable(profile.table_name);
    setTableProfile(profile);
  };

  return (
    <div className="flex-1 min-w-0 overflow-y-auto bg-[#FCFCFC] p-4 sm:p-6 md:p-8">
      <div className="max-w-4xl mx-auto flex flex-col gap-8">
        
        {/* Header */}
        <div>
          <h2 className="text-xl font-bold text-dark m-0">Structured CSV Analytics</h2>
          <p className="text-sm text-gray-400 mt-1">Upload CSV datasets to automatically clean, profile, and index them in the Neon PostgreSQL cloud database.</p>
        </div>

        {/* Upload Component */}
        <UploadCSV onUploadSuccess={handleUploadSuccess} />

        {/* Existing Tables Section */}
        <div className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-gray-50 pb-4 mb-6">
            <div className="flex items-center gap-2">
              <Database className="w-5 h-5 text-primary" />
              <h3 className="text-sm font-bold text-dark">Neon PostgreSQL Database Catalog</h3>
            </div>
            <div className="flex items-center gap-2 sm:gap-4">
              {selectedTable && !loading && (
                <button
                  onClick={() => handleDeleteTable(selectedTable)}
                  className="text-gray-400 hover:text-rose-600 transition-colors flex items-center gap-1.5 text-xs font-bold border border-transparent hover:border-gray-100 px-2.5 py-1 rounded-xl"
                  title="Delete selected table"
                >
                  <Trash2 className="w-4 h-4 text-rose-500" />
                  <span className="text-rose-500">Delete Dataset</span>
                </button>
              )}
              <button 
                onClick={fetchTables} 
                className="text-gray-400 hover:text-primary transition-colors"
                title="Refresh catalog"
                disabled={initialLoading || loading}
              >
                <RefreshCw className={`w-4 h-4 ${(initialLoading || loading) ? 'animate-spin' : ''}`} />
              </button>
            </div>
          </div>

          {/* Initial Loading of Tables Catalog */}
          {initialLoading ? (
            <div className="flex flex-col items-center justify-center py-12 gap-3 bg-secondary/20 rounded-2xl border border-gray-100/50 animate-fade-in">
              <div className="w-8 h-8 border-3 border-primary border-t-transparent rounded-full animate-spin"></div>
              <p className="text-xs font-bold text-dark">Connecting to Neon PostgreSQL &amp; Loading Catalog...</p>
              <p className="text-[11px] text-gray-400">Fetching stored business datasets. Please wait a moment.</p>
            </div>
          ) : tables.length === 0 ? (
            <div className="text-center py-12 text-gray-400 text-sm bg-secondary/20 rounded-2xl border border-gray-100/50">
              <FileSpreadsheet className="w-8 h-8 text-gray-300 mx-auto mb-2" />
              <p className="font-semibold">No datasets found in database</p>
              <p className="text-xs text-gray-400 mt-0.5">Upload a CSV file above to clean, profile, and populate PostgreSQL tables.</p>
            </div>
          ) : (
            <div>
              {/* Table tabs selector */}
              <div className="flex flex-wrap gap-2 mb-6">
                {tables.map((tbl) => (
                  <button
                    key={tbl}
                    onClick={() => handleSelectTable(tbl)}
                    className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition-all border ${
                      selectedTable === tbl
                        ? 'bg-primary border-primary text-white shadow-md shadow-primary/10'
                        : 'bg-secondary/40 border-gray-100 hover:border-gray-200 text-gray-600 hover:bg-secondary/80'
                    }`}
                  >
                    <FileSpreadsheet className="w-3.5 h-3.5" />
                    <span>{tbl}</span>
                  </button>
                ))}
              </div>

              {/* Selected Table details loading */}
              {loading && (
                <div className="flex flex-col items-center justify-center py-12 gap-3 bg-secondary/20 rounded-2xl border border-gray-100/50 animate-fade-in">
                  <div className="w-8 h-8 border-3 border-primary border-t-transparent rounded-full animate-spin"></div>
                  <p className="text-xs font-bold text-dark">Loading Dataset Profile for "{selectedTable}"...</p>
                  <p className="text-[11px] text-gray-400">Calculating statistics, distributions, and null ratios.</p>
                </div>
              )}

              {error && (
                <div className="text-xs text-rose-500 bg-rose-50 border border-rose-100 p-4 rounded-xl mb-4">
                  {error}
                </div>
              )}

              {!loading && tableProfile && (
                <div className="animate-fade-in">
                  <div className="grid grid-cols-2 gap-4 mb-6">
                    <div className="bg-secondary/40 p-4 rounded-2xl border border-gray-50 flex items-center justify-between">
                      <div>
                        <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider">Record Count</span>
                        <span className="text-lg font-black text-dark mt-1 block">{tableProfile.row_count.toLocaleString()}</span>
                      </div>
                      <div className="bg-primary/10 text-primary p-2.5 rounded-xl">
                        <Layers className="w-5 h-5" />
                      </div>
                    </div>
                    
                    <div className="bg-secondary/40 p-4 rounded-2xl border border-gray-50 flex items-center justify-between">
                      <div>
                        <span className="text-xxs font-bold text-gray-400 uppercase tracking-wider">Features Count</span>
                        <span className="text-lg font-black text-dark mt-1 block">{tableProfile.column_count}</span>
                      </div>
                      <div className="bg-primary/10 text-primary p-2.5 rounded-xl">
                        <BarChart2 className="w-5 h-5" />
                      </div>
                    </div>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-sm">
                      <thead>
                        <tr className="border-b border-gray-100 text-gray-400 text-xs">
                          <th className="pb-2 font-medium">Name</th>
                          <th className="pb-2 font-medium">Type</th>
                          <th className="pb-2 font-medium text-right">Null Count (%)</th>
                          <th className="pb-2 font-medium text-right">Unique</th>
                          <th className="pb-2 font-medium pl-6">Stats Details</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-50">
                        {tableProfile.columns.map((col) => (
                          <tr key={col.name} className="hover:bg-secondary/20">
                            <td className="py-3 font-bold text-dark font-mono text-xs">{col.name}</td>
                            <td className="py-3">
                              <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                                col.type === 'numeric' 
                                  ? 'bg-blue-50 text-blue-600' 
                                  : col.type === 'datetime' 
                                  ? 'bg-amber-50 text-amber-600' 
                                  : 'bg-purple-50 text-purple-600'
                              }`}>
                                {col.type}
                              </span>
                            </td>
                            <td className="py-3 text-right font-semibold text-gray-600">
                              {col.null_count > 0 ? `${col.null_count} (${col.null_percentage.toFixed(1)}%)` : '0 (0%)'}
                            </td>
                            <td className="py-3 text-right font-semibold text-gray-600">{col.unique_count}</td>
                            <td className="py-3 pl-6 text-xs text-gray-500 font-medium">
                              {col.type === 'numeric' && col.stats && (
                                <span>Min: {col.stats.min?.toLocaleString()} | Max: {col.stats.max?.toLocaleString()} | Mean: {col.stats.mean?.toFixed(1)}</span>
                              )}
                              {col.type === 'datetime' && col.stats && (
                                <span>Range: {col.stats.min} to {col.stats.max}</span>
                              )}
                              {col.type === 'categorical' && col.stats && (
                                <span>Top: "{col.stats.top_value}" ({col.stats.top_frequency} rows)</span>
                              )}
                              {col.type === 'string' && col.sample_values && (
                                <span className="text-gray-400 truncate max-w-xs block">Samples: {col.sample_values.slice(0, 3).join(', ')}</span>
                              )}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

      </div>
    </div>
  );
}

export default Analytics;
