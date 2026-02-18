import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Docker sets DOCKER_ENV environment variable
const isDocker = process.env.DOCKER_ENV === 'true';

// In Docker, proxy to 'api' service. Locally, proxy to localhost:8000
const apiTarget = isDocker ? 'http://api:8000' : 'http://127.0.0.1:8000';

console.log('🚀 Vite Config:');
console.log('   Environment: ' + (isDocker ? 'DOCKER' : 'LOCAL'));
console.log('   API Target: ' + apiTarget);

export default defineConfig({
    plugins: [react()],
    server: {
        host: '0.0.0.0',
        port: 5173,
        proxy: {
            '/api': {
                target: apiTarget,
                changeOrigin: true,
                secure: false,
                ws: true,
                configure: (proxy, _options) => {
                    proxy.on('error', (err, _req, _res) => {
                        console.log('🔴 Proxy error:', err.message);
                    });
                },
            },
        },
    },
})
