import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
 
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      // ⚠️ Clave para evitar que MUI intente usar Emotion
      "@mui/styled-engine": "@mui/styled-engine-sc",
    },
  },
  optimizeDeps: {
    // opcional: ayuda al pre-bundle de Vite
    include: ["styled-components", "@mui/styled-engine-sc"],
  },
  base: '/',
  server: {
    proxy: {
      "/api": {
        target: "http://localhost:8080/api",
        changeOrigin: true,
        secure: false,
        ws: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
        headers: {
          Origin: "http://localhost:3000",
        },
      },
    },
    port: 3000,
  },
});