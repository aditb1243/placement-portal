import axios from "axios";
import auth from "./store";

const http = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

// inject bearer token into outgoing requests
http.interceptors.request.use((cfg) => {
  const tk = auth.state.token;
  if (tk) {
    cfg.headers.Authorization = `Bearer ${tk}`;
  }
  return cfg;
});

// catch expired or missing auth globally
http.interceptors.response.use(
  (resp) => resp,
  (err) => {
    if (err.response && err.response.status === 401) {
      const endpoint = err.config?.url || "";
      const isAuthRoute =
        endpoint.includes("/auth/login") ||
        endpoint.includes("/auth/quick-login");
      if (!isAuthRoute) {
        auth.logout();
        window.location.href = "/login";
      }
    }
    return Promise.reject(err);
  },
);

export default http;
