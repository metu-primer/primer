import { useState } from 'react';

const INDEX_OPTIONS = [
  { value: 'IndexFlatL2', label: 'Flat L2 (Exact)', description: 'Most accurate, slower for large datasets' },
  { value: 'IndexIVFFlat', label: 'IVF Flat', description: 'Good balance of speed and accuracy' },
  { value: 'IndexIVFPQ', label: 'IVF PQ', description: 'Fastest, uses compression' },
];

const DEVICE_OPTIONS = [
  { value: 'cpu', label: 'CPU' },
  { value: 'cuda', label: 'GPU (CUDA)' },
];

export default function SettingsPanel({ settings, onSettingsChange, isOpen, onToggle }) {
  const [localSettings, setLocalSettings] = useState(settings);

  const handleChange = (key, value) => {
    const newSettings = { ...localSettings, [key]: value };
    setLocalSettings(newSettings);
    onSettingsChange(newSettings);
  };

  return (
    <div className="w-full max-w-4xl mx-auto mb-6">
      {/* Toggle Button */}
      <button
        onClick={onToggle}
        className="flex items-center gap-2 text-gray-600 hover:text-gray-800 transition-colors mb-2"
      >
        <svg
          className={`w-5 h-5 transform transition-transform ${isOpen ? 'rotate-180' : ''}`}
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
        <span className="font-medium">Search Settings</span>
      </button>

      {/* Settings Panel */}
      {isOpen && (
        <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* FAISS Index Type */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Index Type
              </label>
              <select
                value={localSettings.selectedIndex}
                onChange={(e) => handleChange('selectedIndex', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
              >
                {INDEX_OPTIONS.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
              <p className="mt-1 text-xs text-gray-500">
                {INDEX_OPTIONS.find((o) => o.value === localSettings.selectedIndex)?.description}
              </p>
            </div>

            {/* Device Selection */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Device
              </label>
              <select
                value={localSettings.selectedDevice}
                onChange={(e) => handleChange('selectedDevice', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
              >
                {DEVICE_OPTIONS.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Number of Results (k) */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Results (k): {localSettings.k}
              </label>
              <input
                type="range"
                min="1"
                max="50"
                value={localSettings.k}
                onChange={(e) => handleChange('k', parseInt(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>1</span>
                <span>50</span>
              </div>
            </div>

            {/* Threshold */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Threshold: {localSettings.threshold.toFixed(2)}
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={localSettings.threshold}
                onChange={(e) => handleChange('threshold', parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-xs text-gray-500">
                <span>0 (more results)</span>
                <span>1 (strict)</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
