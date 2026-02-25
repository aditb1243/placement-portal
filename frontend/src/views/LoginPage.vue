<template>
  <div
    class="d-flex align-items-center justify-content-center"
    style="min-height: calc(100vh - 56px)"
  >
    <div class="w-100" style="max-width: 420px">
      <div class="text-center mb-4">
        <h3 class="fw-bold mb-1">Campus Placements</h3>
        <p class="text-muted small mb-0">Placement Cell Management System</p>
      </div>

      <div class="card border-0 shadow">
        <div class="card-body p-4">
          <h5 class="card-title text-center mb-3">Sign In</h5>

          <div
            v-if="errText"
            class="alert alert-danger py-2 small alert-dismissible fade show"
          >
            {{ errText }}
            <button
              type="button"
              class="btn-close btn-close-sm"
              @click="errText = ''"
            ></button>
          </div>

          <form @submit.prevent="handleLogin">
            <div class="mb-3">
              <label for="userEmail" class="form-label small fw-semibold"
                >Email</label
              >
              <input
                type="email"
                class="form-control"
                id="userEmail"
                v-model="emailInput"
                required
                placeholder="you@example.com"
                autocomplete="email"
              />
            </div>

            <div class="mb-3">
              <label for="userPass" class="form-label small fw-semibold"
                >Password</label
              >
              <input
                type="password"
                class="form-control"
                id="userPass"
                v-model="passInput"
                required
                minlength="4"
                placeholder="Enter password"
                autocomplete="current-password"
              />
            </div>

            <button
              type="submit"
              class="btn btn-primary w-100 py-2"
              :disabled="busy"
            >
              <span
                v-if="busy"
                class="spinner-border spinner-border-sm me-1"
              ></span>
              {{ busy ? "Signing in..." : "Sign In" }}
            </button>
          </form>

          <div class="text-center mt-3">
            <small class="text-muted">
              Don't have an account?
              <router-link to="/register" class="text-decoration-none"
                >Register here</router-link
              >
            </small>
          </div>
        </div>
      </div>

      <div class="card border-0 shadow mt-3">
        <div class="card-body p-3">
          <p class="text-muted small text-center mb-2 fw-semibold">
            Quick Access
          </p>
          <div class="d-flex gap-2 mb-2">
            <button
              class="btn btn-outline-dark btn-sm flex-fill py-2"
              @click="demoAccess('admin')"
              :disabled="busy"
            >
              <span
                v-if="demoRole === 'admin'"
                class="spinner-border spinner-border-sm me-1"
              ></span>
              Admin Login
            </button>
            <button
              class="btn btn-outline-success btn-sm flex-fill py-2"
              @click="demoAccess('company')"
              :disabled="busy"
            >
              <span
                v-if="demoRole === 'company'"
                class="spinner-border spinner-border-sm me-1"
              ></span>
              HR Login
            </button>
          </div>
          <button
            class="btn btn-outline-primary btn-sm w-100 py-2"
            @click="demoAccess('student')"
            :disabled="busy"
          >
            <span
              v-if="demoRole === 'student'"
              class="spinner-border spinner-border-sm me-1"
            ></span>
            Student Login
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "../api";
import auth from "../store";

export default {
  name: "LoginPage",
  data() {
    return {
      emailInput: "",
      passInput: "",
      errText: "",
      busy: false,
      demoRole: "",
    };
  },
  methods: {
    async handleLogin() {
      this.errText = "";
      this.busy = true;
      try {
        const res = await api.post("/auth/login", {
          email: this.emailInput,
          password: this.passInput,
        });
        const { token, user } = res.data.data;
        auth.login(token, user.role, user.email);
        this.goToDashboard(user.role);
      } catch (err) {
        this.errText = err.response?.data?.message || "login failed";
      } finally {
        this.busy = false;
      }
    },

    async demoAccess(role) {
      this.errText = "";
      this.demoRole = role;
      this.busy = true;

      const presets = {
        admin: {
          email: "admin@placement.edu",
          password: "admin123",
          role: "admin",
        },
        company: {
          email: "hr@democorp.com",
          password: "12345678",
          role: "company",
          company_name: "DemoCorp Pvt Ltd",
          industry: "Information Technology",
          hr_contact: "hr@democorp.com",
          website: "https://democorp.in",
          description: "IT services and consulting",
        },
        student: {
          email: "22f3000655@ds.study.iitm.ac.in",
          password: "12345678",
          role: "student",
          name: "Demo Student",
          branch: "CSE",
          cgpa: 8.5,
          year: 4,
        },
      };

      try {
        const res = await api.post("/auth/quick-login", presets[role]);
        const { token, user } = res.data.data;
        auth.login(token, user.role, user.email);
        this.goToDashboard(user.role);
      } catch (err) {
        this.errText = err.response?.data?.message || "quick login failed";
      } finally {
        this.busy = false;
        this.demoRole = "";
      }
    },

    goToDashboard(role) {
      if (role === "admin") this.$router.push("/admin/dashboard");
      else if (role === "company") this.$router.push("/company/dashboard");
      else if (role === "student") this.$router.push("/student/dashboard");
    },
  },
};
</script>
