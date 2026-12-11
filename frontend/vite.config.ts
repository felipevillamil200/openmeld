import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// En desarrollo, /api y /preview van a la API de Python (en Docker Compose: http://backend:8000).
const api = process.env.VITE_PROXY_API ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": api, "/preview": api } },
});
