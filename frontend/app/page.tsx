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
      .catch(err => {
        setError('Failed to load figures');
        setLoading(false);
      });
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="container mx-auto px-4 py-16">
        <header className="text-center mb-16">
          <h1 className="text-5xl font-bold text-slate-900 mb-4">
            Learn From The Best
          </h1>
          <p className="text-xl text-slate-600">
            Have conversations with history's greatest minds, powered by their original works
          </p>
        </header>

        {loading && (
          <div className="text-center text-slate-600">
            Loading figures...
          </div>
        )}

        {error && (
          <div className="text-center text-red-600">
            {error}
          </div>
        )}

        {!loading && !error && (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8 max-w-6xl mx-auto">
            {figures.map(figure => (
              <Link
                key={figure.id}
                href={`/chat/${figure.slug}`}
                className="bg-white rounded-lg shadow-lg hover:shadow-xl transition-shadow p-6 border border-slate-200 hover:border-slate-300"
              >
                <div className="mb-4">
                  <h2 className="text-2xl font-bold text-slate-900 mb-2">
                    {figure.name}
                  </h2>
                  <div className="text-sm text-slate-500">
                    {figure.birth_date && (
                      <span>
                        {figure.birth_date.split('-')[0]}
                        {figure.death_date && ` - ${figure.death_date.split('-')[0]}`}
                      </span>
                    )}
                    <span className="ml-2 px-2 py-1 bg-slate-100 rounded text-xs">
                      {figure.era}
                    </span>
                  </div>
                </div>
                <p className="text-slate-600 line-clamp-3">
                  {figure.bio}
                </p>
                <div className="mt-4 text-blue-600 font-medium">
                  Start conversation →
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
