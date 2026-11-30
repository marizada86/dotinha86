import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// O front fala com a API pela mesma origem (proxy), então cookies de sessão e CSRF funcionam.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { "/api": process.env.API_URL || "http://localhost:8000" },
  },
});
