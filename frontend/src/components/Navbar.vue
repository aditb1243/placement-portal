<template>
  <nav
    class="navbar navbar-expand-lg navbar-dark shadow-sm py-1"
    style="background-color: #1a1e2e"
  >
    <div class="container">
      <router-link
        class="navbar-brand fw-bold d-flex align-items-center"
        to="/"
      >
        Campus Placements
      </router-link>
      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#mainNav"
      >
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="mainNav">
        <ul class="navbar-nav me-auto">
          <template v-if="authenticated && currentRole === 'admin'">
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/admin/dashboard"
                >Dashboard</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/admin/companies"
                >Companies</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/admin/students"
                >Students</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/admin/drives"
                >Drives</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/admin/applications"
                >Applications</router-link
              >
            </li>
          </template>

          <template v-if="authenticated && currentRole === 'company'">
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/company/dashboard"
                >Dashboard</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/company/profile"
                >Profile</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/company/drives"
                >Drives</router-link
              >
            </li>
          </template>

          <template v-if="authenticated && currentRole === 'student'">
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/student/dashboard"
                >Dashboard</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/student/drives"
                >Browse Drives</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/student/applications"
                >Applications</router-link
              >
            </li>
            <li class="nav-item">
              <router-link
                class="nav-link"
                active-class="active"
                to="/student/profile"
                >Profile</router-link
              >
            </li>
          </template>
        </ul>

        <ul class="navbar-nav">
          <template v-if="!authenticated">
            <li class="nav-item">
              <router-link class="nav-link" to="/login">Login</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link" to="/register"
                >Register</router-link
              >
            </li>
          </template>
          <template v-else>
            <li class="nav-item d-flex align-items-center me-2">
              <span class="badge bg-primary me-1" style="font-size: 0.7rem">{{
                currentRole
              }}</span>
              <span class="text-light small">{{ currentEmail }}</span>
            </li>
            <li class="nav-item">
              <a
                class="btn btn-outline-light btn-sm"
                href="#"
                @click.prevent="handleSignOut"
                >Sign Out</a
              >
            </li>
          </template>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script>
import auth from "../store";

export default {
  name: "Navbar",
  computed: {
    authenticated() {
      return !!auth.state.token;
    },
    currentRole() {
      return auth.state.role;
    },
    currentEmail() {
      return auth.state.email;
    },
  },
  methods: {
    handleSignOut() {
      auth.logout();
      this.$router.push("/login");
    },
  },
};
</script>
