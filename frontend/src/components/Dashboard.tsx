import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, PieChart, Pie, Cell } from 'recharts';
import { Shield, AlertTriangle, CheckCircle, Clock } from 'lucide-react';

const Dashboard: React.FC = () => {
  // Mock data for demonstration
  const threatData = [
    { level: 'Critical', count: 5, color: '#dc2626' },
    { level: 'High', count: 12, color: '#ea580c' },
    { level: 'Medium', count: 23, color: '#d97706' },
    { level: 'Low', count: 45, color: '#65a30d' },
    { level: 'Info', count: 89, color: '#0ea5e9' }
  ];

  const scanStats = [
    { name: 'Total Scans', value: '1,247', icon: Shield, color: 'bg-blue-500' },
    { name: 'Threats Found', value: '85', icon: AlertTriangle, color: 'bg-red-500' },
    { name: 'Clean Files', value: '1,162', icon: CheckCircle, color: 'bg-green-500' },
    { name: 'Avg Scan Time', value: '2.3s', icon: Clock, color: 'bg-purple-500' }
  ];

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Security Scanner Dashboard
        </h1>
        <p className="text-xl text-gray-600">
          Comprehensive security analysis for your applications and files
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {scanStats.map((stat, index) => (
          <div key={index} className="bg-white rounded-xl shadow-lg p-6 border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                <p className="text-2xl font-bold text-gray-900 mt-2">{stat.value}</p>
              </div>
              <div className={`p-3 rounded-full ${stat.color} text-white`}>
                <stat.icon size={24} />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Threat Distribution */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Threat Distribution</h3>
          <BarChart width={400} height={300} data={threatData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="level" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="count" name="Threat Count">
              {threatData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </div>

        {/* Threat Levels Pie */}
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Threat Levels</h3>
          <PieChart width={400} height={300}>
            <Pie
              data={threatData}
              cx="50%"
              cy="50%"
              labelLine={false}
              label={({ level, count }) => `${level}: ${count}`}
              outerRadius={80}
              fill="#8884d8"
              dataKey="count"
            >
              {threatData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
        <div className="flex space-x-4">
          <button className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold transition-colors">
            Scan Project Folder
          </button>
          <button className="bg-green-600 hover:bg-green-700 text-white px-6 py-3 rounded-lg font-semibold transition-colors">
            Upload File for Scan
          </button>
          <button className="bg-purple-600 hover:bg-purple-700 text-white px-6 py-3 rounded-lg font-semibold transition-colors">
            View Scan History
          </button>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;