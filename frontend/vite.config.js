import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// In development, every request that starts with /api is forwarded to Django.
// This avoids CORS problems: the browser thinks it talks to one server.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  return {
    plugins: [react()],
    server: {
      host: true, // listen on the Wi-Fi network, not only on localhost
      allowedHosts: [".trycloudflare.com"],   // new
      port: 5173,
      
      proxy: {
        "/api": {
          target: env.VITE_PROXY_TARGET || "http://localhost:8000",
          changeOrigin: true,
        },
      },
    },
  };
});