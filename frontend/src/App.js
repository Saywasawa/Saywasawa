import { useState } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ORIGINAL_SONG = {
  title: "Faith Like a Mustard Seed",
  style: "Contemporary Worship",
  verse_reference: "Luke 17:5-6",
  author: "Unisah Conteh",
  lyrics: `TITLE: Faith Like a Mustard Seed

VERSE 1: Faith Is Not About Feeling Adequate
Don't let feelings question the scarce of your faith,
Faith's power is not based on your sureness;
Nor rests on your spiritual feelings.

CHORUS:
Just be humble He will see you through
Tho' mind-modest, unworthy you
Just be humble He will see you through
Be his vessel of grace, He'll see you through

VERSE 2:
Don't feel spiritually small,
God can work through your humble call
If you have a willing heart.
Your service flows from His grace impart.

CHORUS:
Just be humble He will see you through
Tho' mind-modest, unworthy you
Just be humble He will see you through
Be his vessel of grace, He'll see you through

VERSE 3:
Your success-leaning culture,
Thinks faith is personal success.
We serve not to earn God's approval,
You are already in God's family.

CHORUS:
Just be humble He will see you through
Tho' mind-modest, unworthy you
Just be humble He will see you through
Be his vessel of grace, He'll see you through`
};

const Home = () => {
  const [song, setSong] = useState(ORIGINAL_SONG);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showOriginal, setShowOriginal] = useState(true);

  const generateSong = async () => {
    setLoading(true);
    setError(null);
    setShowOriginal(false);
    try {
      const response = await axios.post(`${API}/generate-song`, {
        theme: "Having A Mustard Seed-size Faith",
        style: "Contemporary Worship"
      });
      setSong(response.data);
    } catch (e) {
      console.error("Error generating song:", e);
      setError("Failed to generate song. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const viewOriginal = () => {
    setSong(ORIGINAL_SONG);
    setShowOriginal(true);
  };

  const formatLyrics = (lyrics) => {
    if (!lyrics) return null;
    
    return lyrics.split('\n').map((line, index) => {
      const trimmedLine = line.trim();
      
      // Style section headers
      if (trimmedLine.startsWith('TITLE:') || 
          trimmedLine.startsWith('VERSE') || 
          trimmedLine.startsWith('CHORUS:') || 
          trimmedLine.startsWith('BRIDGE:')) {
        return (
          <div key={index} className="font-bold text-amber-600 text-lg mt-6 mb-2">
            {trimmedLine}
          </div>
        );
      }
      
      // Empty lines for spacing
      if (!trimmedLine) {
        return <div key={index} className="h-2" />;
      }
      
      // Regular lyrics
      return (
        <div key={index} className="text-gray-700 leading-relaxed">
          {trimmedLine}
        </div>
      );
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 via-white to-orange-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-amber-200 sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold text-amber-900">
            🌱 Mustard Seed Faith
          </h1>
          <p className="text-sm text-amber-700 mt-1">Luke 17:5-6</p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-5xl mx-auto px-4 py-12">
        {/* Hero Section - Only show when no song is displayed */}
        {false && (
          <div className="text-center mb-12">
            <div className="inline-block p-4 bg-amber-100 rounded-full mb-6">
              <svg 
                className="w-16 h-16 text-amber-600" 
                fill="none" 
                stroke="currentColor" 
                viewBox="0 0 24 24"
              >
                <path 
                  strokeLinecap="round" 
                  strokeLinejoin="round" 
                  strokeWidth={2} 
                  d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" 
                />
              </svg>
            </div>
            
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Faith Like a Mustard Seed
            </h2>
            
            <p className="text-xl text-gray-600 mb-6 max-w-2xl mx-auto leading-relaxed">
              "If you have faith as small as a mustard seed, you can say to this mulberry tree, 
              'Be uprooted and planted in the sea,' and it will obey you."
            </p>
            
            <div className="bg-amber-50 border-l-4 border-amber-500 p-6 max-w-2xl mx-auto text-left rounded-r-lg mb-8">
              <p className="text-gray-700 italic">
                The apostles said to the Lord, "Increase our faith!" He replied, "If you have faith 
                as small as a mustard seed, you can say to this mulberry tree, 'Be uprooted and planted 
                in the sea,' and it will obey you."
              </p>
              <p className="text-amber-700 font-semibold mt-2">— Luke 17:5-6</p>
            </div>

            <button
              onClick={generateSong}
              disabled={loading}
              className="bg-amber-600 hover:bg-amber-700 text-white font-bold py-4 px-8 rounded-full text-lg shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
            >
              {loading ? (
                <span className="flex items-center gap-2">
                  <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  Composing Your Song...
                </span>
              ) : (
                "✨ Generate Your Song"
              )}
            </button>

            {error && (
              <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
                {error}
              </div>
            )}
          </div>
        )}

        {/* Song Display */}
        {song && (
          <div className="bg-white rounded-2xl shadow-2xl p-8 md:p-12 border border-amber-100">
            <div className="flex justify-between items-start mb-8">
              <div>
                <h2 className="text-4xl font-bold text-gray-900 mb-2">
                  {song.title}
                </h2>
                <p className="text-amber-700 font-medium">
                  {song.style} • Based on {song.verse_reference}
                </p>
                {showOriginal && song.author && (
                  <p className="text-gray-600 text-sm mt-1">
                    Written by <span className="font-semibold text-amber-800">{song.author}</span>
                  </p>
                )}
                {showOriginal && (
                  <span className="inline-block mt-2 px-3 py-1 bg-amber-100 text-amber-800 text-sm font-semibold rounded-full">
                    ✨ Original Version
                  </span>
                )}
              </div>
            </div>

            <div className="prose prose-lg max-w-none">
              <div className="bg-gradient-to-r from-amber-50 to-orange-50 p-8 rounded-xl border-l-4 border-amber-500 mb-8">
                {formatLyrics(song.lyrics)}
              </div>
            </div>

            <div className="mt-8 flex gap-4 justify-center flex-wrap">
              {!showOriginal && (
                <button
                  onClick={viewOriginal}
                  className="bg-amber-100 hover:bg-amber-200 text-amber-800 font-bold py-3 px-6 rounded-lg shadow-md hover:shadow-lg transition-all duration-200"
                >
                  📖 View Original Version
                </button>
              )}
              <button
                onClick={generateSong}
                disabled={loading}
                className="bg-amber-600 hover:bg-amber-700 text-white font-bold py-3 px-6 rounded-lg shadow-md hover:shadow-lg transition-all duration-200 disabled:opacity-50"
              >
                {loading ? "Generating..." : showOriginal ? "🤖 Generate AI Version" : "🔄 Generate Another"}
              </button>
            </div>

            {/* Timestamp */}
            {!showOriginal && song.created_at && (
              <div className="mt-8 text-center text-sm text-gray-500">
                Generated on {new Date(song.created_at).toLocaleString()}
              </div>
            )}
          </div>
        )}

        {/* Footer */}
        <footer className="mt-16 text-center text-gray-600 text-sm">
          <p className="mb-2">
            May this song strengthen your faith and remind you of God's mighty power
          </p>
          <p className="text-amber-600 font-semibold">
            "With faith, all things are possible"
          </p>
        </footer>
      </main>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />}>
            <Route index element={<Home />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
