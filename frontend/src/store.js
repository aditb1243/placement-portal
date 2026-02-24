import { reactive } from "vue";

const session = reactive({
  token: localStorage.getItem("token") || "",
  role: localStorage.getItem("role") || "",
  email: localStorage.getItem("email") || "",
});

function persist(key, val) {
  if (val) localStorage.setItem(key, val);
  else localStorage.removeItem(key);
}

export default {
  state: session,

  login(token, role, email) {
    session.token = token;
    session.role = role;
    session.email = email;
    persist("token", token);
    persist("role", role);
    persist("email", email);
  },

  logout() {
    session.token = "";
    session.role = "";
    session.email = "";
    persist("token", null);
    persist("role", null);
    persist("email", null);
  },

  isLoggedIn() {
    return !!session.token;
  },
};
