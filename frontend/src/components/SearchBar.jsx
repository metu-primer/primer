import { useState } from 'react';

export default function SearchBar({ onSearch, isLoading, savedUrls = [] }) {
  const [query, setQuery] = useState('');
  const [folderPath, setFolderPath] = useState('');
  const [showSavedUrls, setShowSavedUrls] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (query.trim() && folderPath.trim()) {
      onSearch({ query: query.trim(), folderPath: folderPath.trim() });
    }
  };

  const selectSavedUrl = (url) => {
    setFolderPath(url);
    setShowSavedUrls(false);
  };

  return (
    <form onSubmit={handleSubmit} className="w-full max-w-4xl mx-auto">
      <div className="flex flex-col gap-4">
        {/* Search Query Input */}
        <div className="relative">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Describe what you're looking for... (e.g., 'a sunset on the beach')"
            className="w-full px-4 py-3 pr-12 text-lg border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
            disabled={isLoading}
          />
          <svg
            className="absolute right-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
        </div>

        {/* Folder Path Input */}
        <div className="relative">
          <input
            type="text"
            value={folderPath}
            onChange={(e) => setFolderPath(e.target.value)}
            onFocus={() => savedUrls.length > 0 && setShowSavedUrls(true)}
            onBlur={() => setTimeout(() => setShowSavedUrls(false), 200)}
            placeholder="Enter folder path (e.g., /Users/yourname/Pictures)"
            className="w-full px-4 py-3 pr-12 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none transition-all"
            disabled={isLoading}
          />
          <svg
            className="absolute right-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z"
            />
          </svg>

          {/* Saved URLs Dropdown */}
          {showSavedUrls && savedUrls.length > 0 && (
            <div className="absolute z-10 w-full mt-1 bg-white border border-gray-300 rounded-lg shadow-lg max-h-48 overflow-auto">
              <div className="px-3 py-2 text-sm text-gray-500 border-b">Recent folders</div>
              {savedUrls.map((url, index) => (
                <button
                  key={index}
                  type="button"
                  onClick={() => selectSavedUrl(url)}
                  className="w-full px-3 py-2 text-left hover:bg-gray-100 text-sm truncate"
                >
                  {url}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Search Button */}
        <button
          type="submit"
          disabled={isLoading || !query.trim() || !folderPath.trim()}
          className="w-full py-3 px-6 bg-blue-600 text-white font-semibold rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
        >
          {isLoading ? (
            <>
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                  fill="none"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                />
              </svg>
              Searching...
            </>
          ) : (
            'Search Images'
          )}
        </button>
      </div>
    </form>
  );
}
