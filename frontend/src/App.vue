<template>
  <div class="d-flex flex-column" style="min-height: 100vh">
    <Navbar :key="sessionKey" />
    <main class="flex-fill" :class="isGuestPage ? '' : 'container py-3'">
      <router-view />
    </main>
  </div>
</template>

<script>
import Navbar from "./components/Navbar.vue";
import auth from "./store";

export default {
  name: "App",
  components: { Navbar },
  computed: {
    sessionKey() {
      return auth.state.token + auth.state.role;
    },
    isGuestPage() {
      const current = this.$route.path;
      return current === "/login" || current === "/register" || current === "/";
    },
  },
};
</script>

<style>
body {
  background: #eef1f5;
  font-family:
    "Segoe UI",
    system-ui,
    -apple-system,
    sans-serif;
}
</style>
