import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, PieChart, Pie, Cell, ResponsiveContainer } from 'recharts';
import config from './config';

function App() {
  const [scanResult, setScanResult] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [scanHistory, setScanHistory] = useState([]);
  const [scanStats, setScanStats] = useState(null);
  const [systemMetrics, setSystemMetrics] = useState(null);
  const [threatsSummary, setThreatsSummary] = useState(null);
  const [activeTab, setActiveTab] = useState('dashboard');

  // Create axios instance with base URL
  const api = axios.create({
    baseURL: config.apiBaseUrl
  });

  // Цвета для уровней угроз
  const threatColors = {
    critical: '#dc2626',
    high: '#ea580c',
    medium: '#d97706',
    low: '#65a30d',
    info: '#0ea5e9'
  };

  // Загрузка данных при монтировании
  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(loadDashboardData, 10000); // Обновление каждые 10 секунд
    return () => clearInterval(interval);
  }, []);

  const loadDashboardData = async () => {
    try {
      const [historyRes, statsRes, metricsRes, threatsRes] = await Promise.all([
        api.get('/api/v1/history/scans?limit=20'),
        api.get('/api/v1/history/scans/stats'),
        api.get('/api/v1/history/system/metrics'),
        api.get('/api/v1/history/threats/summary')
      ]);
      
      setScanHistory(historyRes.data.scans || []);
      setScanStats(statsRes.data);
      setSystemMetrics(metricsRes.data);
      setThreatsSummary(threatsRes.data);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    const files = e.dataTransfer.files;
    if (files && files[0]) {
      await handleFileUpload(files[0]);
    }
  };

  const handleFileInput = async (e) => {
    const files = e.target.files;
    if (files && files[0]) {
      await handleFileUpload(files[0]);
    }
  };

  const handleFileUpload = async (file) => {
    setIsUploading(true);
    setScanResult(null);
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await api.post('/api/v1/files/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setScanResult(response.data);
      // Перезагружаем данные после сканирования
      setTimeout(loadDashboardData, 1000);
    } catch (error) {
      console.error('Upload error:', error);
      alert('Error uploading file: ' + (error.response?.data?.detail || error.message));
    } finally {
      setIsUploading(false);
    }
  };

  const getThreatLevelColor = (level) => {
    return threatColors[level] || 'bg-gray-500';
  };

  // Подготовка данных для графиков
  const prepareThreatChartData = () => {
    if (!threatsSummary?.threat_distribution) return [];
    return Object.entries(threatsSummary.threat_distribution).map(([level, count]) => ({
      level: level.toUpperCase(),
      count,
      color: threatColors[level]
    }));
  };

  const prepareScanHistoryChart = () => {
    return scanHistory.slice(0, 10).map(scan => ({
      name: scan.filename?.substring(0, 10) + '...',
      threats: scan.threats_found,
      duration: scan.duration
    })).reverse();
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50 p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
            🔒 Security Scanner
          </h1>
          <p className="text-xl text-gray-600">
            Comprehensive security analysis with real-time monitoring
          </p>
        </div>

        {/* Navigation Tabs */}
        <div className="flex space-x-2 mb-8 bg-white rounded-lg p-1 shadow-sm">
          {['dashboard', 'upload', 'history'].map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`flex-1 py-3 px-4 rounded-md font-semibold transition-colors ${
                activeTab === tab
                  ? 'bg-blue-600 text-white shadow-md'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {tab === 'dashboard' && '📊 Dashboard'}
              {tab === 'upload' && '📁 File Upload'}
              {tab === 'history' && '📜 Scan History'}
            </button>
          ))}
        </div>

        {/* Dashboard Tab */}
        {activeTab === 'dashboard' && (
          <div className="space-y-6">
            {/* Statistics Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-blue-500">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600">Total Scans</p>
                    <p className="text-2xl font-bold text-gray-900">
                      {scanStats?.total_scans || 0}
                    </p>
                  </div>
                  <div className="p-3 bg-blue-100 rounded-full">
                    <span className="text-blue-600 text-xl">📊</span>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-green-500">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600">Files with Threats</p>
                    <p className="text-2xl font-bold text-gray-900">
                      {threatsSummary?.files_with_threats || 0}
                    </p>
                  </div>
                  <div className="p-3 bg-green-100 rounded-full">
                    <span className="text-green-600 text-xl">⚠️</span>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-red-500">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600">Total Threats</p>
                    <p className="text-2xl font-bold text-gray-900">
                      {threatsSummary?.total_threats_found || 0}
                    </p>
                  </div>
                  <div className="p-3 bg-red-100 rounded-full">
                    <span className="text-red-600 text-xl">🔍</span>
                  </div>
                </div>
              </div>

              <div className="bg-white rounded-xl shadow-lg p-6 border-l-4 border-purple-500">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-600">Avg Scan Time</p>
                    <p className="text-2xl font-bold text-gray-900">
                      {scanStats?.average_duration ? `${scanStats.average_duration}s` : '0s'}
                    </p>
                  </div>
                  <div className="p-3 bg-purple-100 rounded-full">
                    <span className="text-purple-600 text-xl">⏱️</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Charts Row */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Threats Distribution Pie Chart */}
              <div className="bg-white rounded-xl shadow-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Threat Distribution</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={prepareThreatChartData()}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ level, count }) => `${level}: ${count}`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="count"
                      >
                        {prepareThreatChartData().map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Recent Scans Bar Chart */}
              <div className="bg-white rounded-xl shadow-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Scans</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={prepareScanHistoryChart()}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="threats" fill="#ef4444" name="Threats Found" />
                      <Bar dataKey="duration" fill="#3b82f6" name="Duration (s)" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* System Metrics and Recent Scans */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* System Metrics */}
              <div className="bg-white rounded-xl shadow-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">System Metrics</h3>
                {systemMetrics ? (
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Memory Usage:</span>
                      <span className="font-semibold">{systemMetrics.memory_usage_mb} MB</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">CPU Usage:</span>
                      <span className="font-semibold">{systemMetrics.cpu_percent}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Active Threads:</span>
                      <span className="font-semibold">{systemMetrics.active_threads}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Available Memory:</span>
                      <span className="font-semibold">{systemMetrics.system_metrics?.available_memory_gb} GB</span>
                    </div>
                  </div>
                ) : (
                  <p className="text-gray-500">Loading system metrics...</p>
                )}
              </div>

              {/* Quick Actions */}
              <div className="bg-white rounded-xl shadow-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
                <div className="space-y-3">
                  <button
                    onClick={() => setActiveTab('upload')}
                    className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 px-4 rounded-lg font-semibold transition-colors text-center"
                  >
                    📁 Scan New File
                  </button>
                  <button
                    onClick={() => setActiveTab('history')}
                    className="w-full bg-green-600 hover:bg-green-700 text-white py-3 px-4 rounded-lg font-semibold transition-colors text-center"
                  >
                    📜 View Full History
                  </button>
                  <button
                    onClick={loadDashboardData}
                    className="w-full bg-gray-600 hover:bg-gray-700 text-white py-3 px-4 rounded-lg font-semibold transition-colors text-center"
                  >
                    🔄 Refresh Data
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* File Upload Tab */}
        {activeTab === 'upload' && (
          <div className="space-y-6">
            {/* Upload Section */}
            <div className="bg-white rounded-xl shadow-lg p-6 md:p-8">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">File Security Scan</h2>
              
              <div 
                className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                  dragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 bg-gray-50'
                } ${isUploading ? 'opacity-50' : ''}`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <div className="text-4xl mb-4">📁</div>
                <p className="text-lg font-semibold text-gray-700 mb-2">
                  Drag and drop your file here
                </p>
                <p className="text-gray-500 mb-4">or</p>
                <label className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold cursor-pointer transition-colors inline-block">
                  Browse Files
                  <input
                    type="file"
                    className="hidden"
                    onChange={handleFileInput}
                    disabled={isUploading}
                  />
                </label>
                <p className="text-sm text-gray-500 mt-4">
                  Supports: .php, .js, .py, .java, .html, .xml, .json and more
                </p>
              </div>

              {isUploading && (
                <div className="mt-4 text-center">
                  <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                  <p className="text-blue-600 mt-2">Scanning file...</p>
                </div>
              )}
            </div>

            {/* Scan Results */}
            {scanResult && (
              <div className="bg-white rounded-xl shadow-lg p-6">
                <h2 className="text-2xl font-bold text-gray-900 mb-6">Scan Results</h2>
                
                {/* Summary Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-6 mb-8">
                  <div className="bg-gray-50 rounded-lg p-4 text-center">
                    <p className="text-sm text-gray-600">File Name</p>
                    <p className="font-semibold text-gray-900 truncate">{scanResult.filename}</p>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-4 text-center">
                    <p className="text-sm text-gray-600">Threats Found</p>
                    <p className={`font-semibold text-xl ${
                      scanResult.threats_found > 0 ? 'text-red-600' : 'text-green-600'
                    }`}>
                      {scanResult.threats_found}
                    </p>
                  </div>
                  <div className="bg-gray-50 rounded-lg p-4 text-center">
                    <p className="text-sm text-gray-600">Scan Duration</p>
                    <p className="font-semibold text-gray-900">{scanResult.scan_duration.toFixed(2)}s</p>
                  </div>
                </div>

                {/* Threat Breakdown */}
                <div className="mb-8">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Threat Levels</h3>
                  <div className="flex flex-wrap gap-2">
                    {Object.entries(scanResult.threat_summary).map(([level, count]) => (
                      <div key={level} className="flex-1 min-w-[100px] text-center">
                        <div className={`${getThreatLevelColor(level)} text-white py-2 rounded-t-lg text-sm`}>
                          {level.charAt(0).toUpperCase() + level.slice(1)}
                        </div>
                        <div className="bg-gray-100 py-2 rounded-b-lg">
                          <span className="font-bold text-gray-900">{count}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Vulnerabilities List */}
                {scanResult.vulnerabilities.length > 0 ? (
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">Detected Vulnerabilities</h3>
                    <div className="space-y-4">
                      {scanResult.vulnerabilities.map((vuln, index) => (
                        <div key={index} className="border border-gray-200 rounded-lg p-4">
                          <div className="flex items-center justify-between mb-2">
                            <span className={`px-3 py-1 rounded-full text-white text-sm ${getThreatLevelColor(vuln.threat_level)}`}>
                              {vuln.threat_level.toUpperCase()}
                            </span>
                          </div>
                          <h4 className="font-semibold text-gray-900 mb-2">{vuln.name}</h4>
                          <p className="text-gray-600">{vuln.description}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="text-center py-8">
                    <div className="text-green-500 text-6xl mb-4">✓</div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">No Threats Detected</h3>
                    <p className="text-gray-600">The file appears to be clean and secure.</p>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* History Tab */}
        {activeTab === 'history' && (
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Scan History</h2>
            
            {scanHistory.length > 0 ? (
              <div className="space-y-4">
                {scanHistory.map((scan, index) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition-colors">
                    <div className="flex flex-col md:flex-row md:items-center md:justify-between">
                      <div className="flex-1">
                        <h4 className="font-semibold text-gray-900 truncate">{scan.filename}</h4>
                        <p className="text-sm text-gray-600">
                          {new Date(scan.scan_date).toLocaleString()} • {formatFileSize(scan.file_size || 0)}
                        </p>
                      </div>
                      <div className="flex items-center space-x-4 mt-2 md:mt-0">
                        <span className={`px-3 py-1 rounded-full text-sm ${
                          scan.threats_found > 0 ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'
                        }`}>
                          {scan.threats_found} threats
                        </span>
                        <span className="text-sm text-gray-600">{scan.duration?.toFixed(2)}s</span>
                      </div>
                    </div>
                    {scan.threat_summary && Object.values(scan.threat_summary).some(count => count > 0) && (
                      <div className="flex flex-wrap gap-2 mt-3">
                        {Object.entries(scan.threat_summary).map(([level, count]) => (
                          count > 0 && (
                            <span
                              key={level}
                              className={`px-2 py-1 rounded text-xs text-white ${getThreatLevelColor(level)}`}
                            >
                              {level}: {count}
                            </span>
                          )
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <div className="text-gray-400 text-6xl mb-4">📝</div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">No Scan History</h3>
                <p className="text-gray-600">Upload files to see scan history here.</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;