// vite.config.js
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: '0.0.0.0',
  },
  // JSX files के लिए समर्थन जोड़ें
  resolve: {
    extensions: ['.js', '.jsx', '.json'],
  }
});