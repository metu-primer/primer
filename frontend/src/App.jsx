import { useState, useEffect } from 'react';
import SearchBar from './components/SearchBar';
import ImageGrid from './components/ImageGrid';
import SettingsPanel from './components/SettingsPanel';
import { searchImages, getSettings } from './services/api';

const DEFAULT_SETTINGS = {
  selectedIndex: 'IndexFlatL2',
  k: 5,
  selectedDevice: 'cpu',
  threshold: 0.1,
  savedUrls: [],
  language: 'en',
};

function App() {
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [images, setImages] = useState([]);
  const [suggestion, setSuggestion] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [warnings, setWarnings] = useState([]);

  // Load settings on mount
  useEffect(() => {
    const loadSettings = async () => {
      try {
        const savedSettings = await getSettings();
        setSettings((prev) => ({
          ...prev,
          ...savedSettings,
          k: savedSettings.k || DEFAULT_SETTINGS.k,
          threshold: savedSettings.threshold ?? DEFAULT_SETTINGS.threshold,
        }));
      } catch (err) {
        console.warn('Could not load settings:', err);
      }
    };
    loadSettings();
  }, []);

  const handleSearch = async ({ query, folderPath }) => {
    setIsLoading(true);
    setError(null);
    setWarnings([]);
    setImages([]);

    try {
      const result = await searchImages({
        query,
        folderPath,
        k: settings.k,
        selectedIndex: settings.selectedIndex,
        selectedDevice: settings.selectedDevice,
        threshold: settings.threshold,
        language: settings.language,
      });

      setImages(result.images || []);
      setSuggestion(result.query || query);

      if (result.warnings && result.warnings.length > 0) {
        setWarnings(result.warnings);
      }

      // Update saved URLs in settings
      if (folderPath && !settings.savedUrls.includes(folderPath)) {
        setSettings((prev) => ({
          ...prev,
          savedUrls: [folderPath, ...prev.savedUrls].slice(0, 10),
        }));
      }
    } catch (err) {
      setError(err.message || 'Search failed. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                />
              </svg>
            </div>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">PRIMER Image Search</h1>
              <p className="text-sm text-gray-500">Search your images using natural language</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Settings Panel */}
        <SettingsPanel
          settings={settings}
          onSettingsChange={setSettings}
          isOpen={settingsOpen}
          onToggle={() => setSettingsOpen(!settingsOpen)}
        />

        {/* Search Bar */}
        <SearchBar
          onSearch={handleSearch}
          isLoading={isLoading}
          savedUrls={settings.savedUrls}
        />

        {/* Error Message */}
        {error && (
          <div className="mt-6 max-w-4xl mx-auto p-4 bg-red-50 border border-red-200 rounded-lg">
            <div className="flex items-center gap-2 text-red-800">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
              <span className="font-medium">Error:</span> {error}
            </div>
          </div>
        )}

        {/* Warnings */}
        {warnings.length > 0 && (
          <div className="mt-6 max-w-4xl mx-auto p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
            <div className="flex items-start gap-2 text-yellow-800">
              <svg className="w-5 h-5 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                />
              </svg>
              <div>
                <span className="font-medium">Warnings:</span>
                <ul className="mt-1 text-sm list-disc list-inside">
                  {warnings.map((w, i) => (
                    <li key={i}>{w}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}

        {/* Results */}
        <ImageGrid images={images} suggestion={suggestion} />

        {/* Empty State */}
        {!isLoading && images.length === 0 && !error && (
          <div className="mt-16 text-center">
            <div className="w-24 h-24 mx-auto mb-4 bg-gray-200 rounded-full flex items-center justify-center">
              <svg className="w-12 h-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"
                />
              </svg>
            </div>
            <h3 className="text-lg font-medium text-gray-900">No images yet</h3>
            <p className="mt-1 text-gray-500">
              Enter a search query and folder path to find similar images
            </p>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-auto">
        <div className="max-w-7xl mx-auto px-4 py-4 text-center text-sm text-gray-500">
          PRIMER Image Search Engine - Powered by CLIP & FAISS
        </div>
      </footer>
    </div>
  );
}

export default App;
