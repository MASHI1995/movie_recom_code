import {defineConfig} from "vite";
import vue from "@vitejs/plugin-vue";
import {resolve} from "path";

const excludeComponents = ['LightIcon', 'DarkIcon']

export default defineConfig({
    base: "/static/",
    resolve: {
        alias: [
            {
                find: '@',
                replacement: resolve(__dirname, './src')
            }
        ]
    },
    plugins: [
        vue(),
    ],
    server: {
        proxy: {
            '/api': {
                target: 'http://127.0.0.1:5000',
                changeOrigin: true,
            },
            '/search_name_kg': {
                target: 'http://127.0.0.1:5000',
                changeOrigin: true,
            }
        },
        fs: {
            strict: false,
            allow: ['..']
        }
    },
    publicDir: 'public'
});
