
import React from 'react';

const DnaIcon = () => (
    <svg xmlns="http://www.w3.org/2000/svg" className="h-8 w-8 text-blue-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M12 6a9 9 0 100 12A9 9 0 0012 6zm-2.293 3.293a1 1 0 011.414 0l.001.001.001.001a1 1 0 010 1.414l-2 2a1 1 0 01-1.414-1.414l2-2.001z" />
    </svg>
);


export const Header = () => {
  return (
    <header className="bg-white shadow-md">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <div className="flex items-center space-x-3">
            <DnaIcon/>
            <h1 className="text-2xl font-bold text-gray-800">AI Genetic Counsellor</h1>
        </div>
        <p className="text-sm text-gray-500 hidden md:block">Your Health, Decoded.</p>
      </div>
    </header>
  );
};