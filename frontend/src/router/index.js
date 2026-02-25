import { createRouter, createWebHistory } from "vue-router";
import auth from "../store";

const routeMap = [
  {
    path: "/",
    redirect: () => {
      if (auth.isLoggedIn()) {
        return dashboardFor(auth.state.role);
      }
      return "/login";
    },
  },
  {
    path: "/login",
    name: "Login",
    component: () => import("../views/LoginPage.vue"),
    meta: { guest: true },
  },
  {
    path: "/register",
    name: "Register",
    component: () => import("../views/RegisterPage.vue"),
    meta: { guest: true },
  },

  // admin section
  {
    path: "/admin/dashboard",
    name: "AdminDashboard",
    component: () => import("../views/AdminDashboard.vue"),
    meta: { requiresAuth: true, role: "admin" },
  },
  {
    path: "/admin/companies",
    name: "AdminCompanies",
    component: () => import("../views/AdminCompanies.vue"),
    meta: { requiresAuth: true, role: "admin" },
  },
  {
    path: "/admin/students",
    name: "AdminStudents",
    component: () => import("../views/AdminStudents.vue"),
    meta: { requiresAuth: true, role: "admin" },
  },
  {
    path: "/admin/drives",
    name: "AdminDrives",
    component: () => import("../views/AdminDrives.vue"),
    meta: { requiresAuth: true, role: "admin" },
  },
  {
    path: "/admin/applications",
    name: "AdminApplications",
    component: () => import("../views/AdminApplications.vue"),
    meta: { requiresAuth: true, role: "admin" },
  },

  // company section
  {
    path: "/company/dashboard",
    name: "CompanyDashboard",
    component: () => import("../views/CompanyDashboard.vue"),
    meta: { requiresAuth: true, role: "company" },
  },
  {
    path: "/company/profile",
    name: "CompanyProfile",
    component: () => import("../views/CompanyProfile.vue"),
    meta: { requiresAuth: true, role: "company" },
  },
  {
    path: "/company/drives",
    name: "CompanyDrives",
    component: () => import("../views/CompanyDrives.vue"),
    meta: { requiresAuth: true, role: "company" },
  },
  {
    path: "/company/drives/:id/applications",
    name: "CompanyApplications",
    component: () => import("../views/CompanyApplications.vue"),
    meta: { requiresAuth: true, role: "company" },
  },

  // student section
  {
    path: "/student/dashboard",
    name: "StudentDashboard",
    component: () => import("../views/StudentDashboard.vue"),
    meta: { requiresAuth: true, role: "student" },
  },
  {
    path: "/student/profile",
    name: "StudentProfile",
    component: () => import("../views/StudentProfile.vue"),
    meta: { requiresAuth: true, role: "student" },
  },
  {
    path: "/student/drives",
    name: "StudentDrives",
    component: () => import("../views/StudentDrives.vue"),
    meta: { requiresAuth: true, role: "student" },
  },
  {
    path: "/student/applications",
    name: "StudentApplications",
    component: () => import("../views/StudentApplications.vue"),
    meta: { requiresAuth: true, role: "student" },
  },
  {
    path: "/student/history",
    name: "StudentHistory",
    component: () => import("../views/StudentHistory.vue"),
    meta: { requiresAuth: true, role: "student" },
  },

  // fallback
  {
    path: "/:pathMatch(.*)*",
    redirect: "/",
  },
];

function dashboardFor(role) {
  if (role === "admin") return "/admin/dashboard";
  if (role === "company") return "/company/dashboard";
  if (role === "student") return "/student/dashboard";
  return "/login";
}

const router = createRouter({
  history: createWebHistory(),
  routes: routeMap,
});

router.beforeEach((to, from, next) => {
  const loggedIn = auth.isLoggedIn();
  const userRole = auth.state.role;

  if (to.meta.requiresAuth && !loggedIn) {
    return next("/login");
  }

  if (to.meta.role && to.meta.role !== userRole) {
    return next(dashboardFor(userRole));
  }

  if (to.meta.guest && loggedIn) {
    return next(dashboardFor(userRole));
  }

  next();
});

export default router;
