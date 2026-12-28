import axios from "axios";

const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL || "https://study-assistant-api-tawny.vercel.app",
});
export default api;