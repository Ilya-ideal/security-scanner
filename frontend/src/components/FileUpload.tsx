import React, { useState } from 'react';
import { Upload, Shield, AlertTriangle } from 'lucide-react';
import axios from 'axios';

const FileUpload: React.FC = () => {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [scanResult, setScanResult] = useState<any>(null);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      await handleFileUpload(files[0]);
    }
  };

  const handleFileInput = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      await handleFileUpload(files[0]);
    }
  };

  const handleFileUpload = async (file: File) => {
    setIsUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('http://localhost:8000/api/v1/files/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setScanResult(response.data);
    } catch (error) {
      console.error('Upload error:', error);
    } finally {
      setIsUploading(false);
    }
  };

  const getThreatLevelColor = (level: string) => {
    const colors = {
      critical: 'bg-red-500',
      high: 'bg-orange-500',
      medium: 'bg-yellow-500',
      low: 'bg-green-500',
      info: 'bg-blue-500'
    };
    return colors[level as keyof typeof colors] || 'bg-gray-500';
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">File Security Scan</h1>
        <p className="text-lg text-gray-600">
          Upload files to scan for security vulnerabilities and threats
        </p>
      </div>

      {/* Upload Area */}
      <div
        className={`border-2 border-dashed rounded-xl p-12 text-center transition-colors ${
          isDragging ? 'border-blue-500 bg-blue-50' : 'border-gray-300 bg-white'
        } ${isUploading ? 'opacity-50' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        <Upload size={48} className="mx-auto text-gray-400 mb-4" />
        <p className="text-lg font-semibold text-gray-700 mb-2">
          Drag and drop your file here
        </p>
        <p className="text-gray-500 mb-4">or</p>
        <label className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold cursor-pointer transition-colors">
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

      {/* Scan Results */}
      {scanResult && (
        <div className="mt-8 bg-white rounded-xl shadow-lg p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Scan Results</h2>
          
          {/* Summary */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-sm text-gray-600">File Name</p>
              <p className="font-semibold text-gray-900">{scanResult.filename}</p>
            </div>
            <div className="bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-sm text-gray-600">Threats Found</p>
              <p className="font-semibold text-red-600 text-xl">{scanResult.threats_found}</p>
            </div>
            <div className="bg-gray-50 rounded-lg p-4 text-center">
              <p className="text-sm text-gray-600">Scan Duration</p>
              <p className="font-semibold text-gray-900">{scanResult.scan_duration.toFixed(2)}s</p>
            </div>
          </div>

          {/* Threat Breakdown */}
          <div className="mb-8">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Threat Breakdown</h3>
            <div className="flex space-x-2">
              {Object.entries(scanResult.threat_summary).map(([level, count]) => (
                <div key={level} className="flex-1 text-center">
                  <div className={`${getThreatLevelColor(level)} text-white py-2 rounded-t-lg`}>
                    {level.charAt(0).toUpperCase() + level.slice(1)}
                  </div>
                  <div className="bg-gray-100 py-2 rounded-b-lg">
                    <span className="font-bold text-gray-900">{count as number}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Vulnerabilities List */}
          {scanResult.vulnerabilities.length > 0 && (
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Detected Vulnerabilities</h3>
              <div className="space-y-4">
                {scanResult.vulnerabilities.map((vuln: any, index: number) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <span className={`px-3 py-1 rounded-full text-white text-sm ${getThreatLevelColor(vuln.threat_level)}`}>
                        {vuln.threat_level.toUpperCase()}
                      </span>
                      <span className="text-sm text-gray-500">Line {vuln.line_number || 'N/A'}</span>
                    </div>
                    <h4 className="font-semibold text-gray-900 mb-2">{vuln.name}</h4>
                    <p className="text-gray-600 mb-2">{vuln.description}</p>
                    {vuln.code_snippet && (
                      <div className="bg-gray-100 p-3 rounded-lg font-mono text-sm">
                        <code>{vuln.code_snippet}</code>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {scanResult.threats_found === 0 && (
            <div className="text-center py-8">
              <CheckCircle size={64} className="mx-auto text-green-500 mb-4" />
              <h3 className="text-xl font-semibold text-gray-900 mb-2">No Threats Detected</h3>
              <p className="text-gray-600">The file appears to be clean and secure.</p>
            </div>
          )}
        </div>
      )}

      {isUploading && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center">
          <div className="bg-white rounded-lg p-8 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-lg font-semibold text-gray-900">Scanning File...</p>
            <p className="text-gray-600">This may take a few moments</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default FileUpload;