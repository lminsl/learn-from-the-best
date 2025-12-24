'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';

interface Figure {
  id: number;
  slug: string;
  name: string;
  birth_date: string | null;
  death_date: string | null;
  era: string;
  bio: string;
}

// Avatar icons for each figure
const avatarMap: Record<string, string> = {
  'marcus-aurelius': '🏛️',
  'sam-altman': '🤖',
  'paul-graham': '📝'
};

const gradientMap: Record<string, string> = {
  'marcus-aurelius': 'from-amber-500 to-orange-600',
  'sam-altman': 'from-blue-500 to-indigo-600',
  'paul-graham': 'from-purple-500 to-pink-600'
};

export default function Home() {
  const [figures, setFigures] = useState<Figure[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('http://localhost:8000/api/figures')
      .then(res => res.json())
      .then(data => {
        setFigures(data);
        setLoading(false);
      })
      .catch(() => {
        setError('Failed to load figures');
        setLoading(false);
      });
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50">
      {/* Animated background */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-purple-300 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob"></div>
        <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-indigo-300 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-2000"></div>
        <div className="absolute top-1/2 left-1/2 w-80 h-80 bg-pink-300 rounded-full mix-blend-multiply filter blur-xl opacity-20 animate-blob animation-delay-4000"></div>
      </div>

      <div className="container mx-auto px-4 py-16 relative z-10">
        <header className="text-center mb-16 space-y-4">
          <div className="inline-block mb-4">
            <span className="text-6xl">💡</span>
          </div>
          <h1 className="text-6xl md:text-7xl font-bold bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 bg-clip-text text-transparent mb-6">
            Learn From The Best
          </h1>
          <p className="text-xl md:text-2xl text-slate-700 max-w-3xl mx-auto font-light">
            Have meaningful conversations with history's greatest minds
          </p>
          <p className="text-base text-slate-500 max-w-2xl mx-auto">
            Every response is grounded in original source material with accurate citations
          </p>
        </header>

        {loading && (
          <div className="text-center">
            <div className="inline-flex items-center space-x-2 bg-white px-6 py-3 rounded-full shadow-lg">
              <div className="w-2 h-2 bg-indigo-600 rounded-full animate-bounce"></div>
              <div className="w-2 h-2 bg-purple-600 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
              <div className="w-2 h-2 bg-pink-600 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
              <span className="ml-2 text-slate-600 font-medium">Loading...</span>
            </div>
          </div>
        )}

        {error && (
          <div className="max-w-md mx-auto bg-red-50 border-2 border-red-200 rounded-2xl px-6 py-4 text-center">
            <span className="text-2xl mb-2 block">⚠️</span>
            <p className="text-red-700 font-medium">{error}</p>
          </div>
        )}

        {!loading && !error && (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-6xl mx-auto">
            {figures.map(figure => (
              <Link
                key={figure.id}
                href={`/chat/${figure.slug}`}
                className="group relative bg-white rounded-2xl shadow-xl hover:shadow-2xl transition-all duration-300 p-8 border-2 border-transparent hover:border-indigo-200 hover:-translate-y-2"
              >
                {/* Avatar with gradient background */}
                <div className={`absolute -top-6 left-8 w-16 h-16 bg-gradient-to-br ${gradientMap[figure.slug]} rounded-2xl shadow-lg flex items-center justify-center text-3xl transform group-hover:scale-110 transition-transform duration-300`}>
                  {avatarMap[figure.slug]}
                </div>

                <div className="mt-8 mb-4">
                  <h2 className="text-2xl font-bold text-slate-900 mb-3 group-hover:text-indigo-600 transition-colors">
                    {figure.name}
                  </h2>
                  <div className="flex items-center gap-2 text-sm text-slate-500">
                    {figure.birth_date && (
                      <span className="font-medium">
                        {figure.birth_date.split('-')[0]}
                        {figure.death_date && ` - ${figure.death_date.split('-')[0]}`}
                      </span>
                    )}
                    <span className="px-3 py-1 bg-gradient-to-r from-indigo-50 to-purple-50 text-indigo-700 rounded-full text-xs font-semibold border border-indigo-100">
                      {figure.era}
                    </span>
                  </div>
                </div>

                <p className="text-slate-600 leading-relaxed mb-6 line-clamp-4">
                  {figure.bio}
                </p>

                <div className="flex items-center text-indigo-600 font-semibold group-hover:text-indigo-700">
                  <span>Start conversation</span>
                  <svg className="w-5 h-5 ml-2 transform group-hover:translate-x-2 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
                  </svg>
                </div>

                {/* Decorative corner */}
                <div className={`absolute top-0 right-0 w-20 h-20 bg-gradient-to-br ${gradientMap[figure.slug]} opacity-5 rounded-bl-full`}></div>
              </Link>
            ))}
          </div>
        )}

        {/* Footer */}
        <footer className="mt-20 text-center text-slate-500 text-sm">
          <p>Built with original source material and AI</p>
        </footer>
      </div>
    </div>
  );
}
