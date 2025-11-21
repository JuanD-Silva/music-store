import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: "0.0.0.0",
    port: 5173,
    allowedHosts: [
      "ec2-3-237-106-139.compute-1.amazonaws.com",
      "34.197.49.226"
    ],
  },
});
