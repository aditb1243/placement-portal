<template>
  <div>
    <h2 class="mb-4">Company Dashboard</h2>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-if="errText" class="alert alert-danger alert-dismissible fade show">
      {{ errText }}
      <button type="button" class="btn-close" @click="errText = ''"></button>
    </div>

    <div v-if="!busy && overview">
      <div v-if="!overview.approved" class="alert alert-warning">
        Your company is pending admin approval. You cannot create placement
        drives until approved.
      </div>

      <div class="row g-3 mb-4">
        <div class="col-md-4">
          <div class="card border-primary h-100">
            <div class="card-body text-center">
              <h5 class="card-title text-muted">Approval Status</h5>
              <h4>
                <span
                  class="badge"
                  :class="
                    overview.approved ? 'bg-success' : 'bg-warning text-dark'
                  "
                >
                  {{ overview.profile.approval_status }}
                </span>
              </h4>
            </div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="card border-info h-100">
            <div class="card-body text-center">
              <h5 class="card-title text-muted">Total Drives</h5>
              <h2 class="text-info">{{ overview.total_drives }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-4">
          <div class="card border-success h-100">
            <div class="card-body text-center">
              <h5 class="card-title text-muted">Total Applications</h5>
              <h2 class="text-success">{{ overview.total_applications }}</h2>
            </div>
          </div>
        </div>
      </div>

      <div class="card mb-4">
        <div class="card-body">
          <h5 class="card-title">Company Info</h5>
          <div class="row">
            <div class="col-md-6">
              <p>
                <strong>Company Name:</strong>
                {{ overview.profile.company_name }}
              </p>
              <p>
                <strong>Industry:</strong>
                {{ overview.profile.industry || "-" }}
              </p>
              <p>
                <strong>HR Contact:</strong>
                {{ overview.profile.hr_contact || "-" }}
              </p>
            </div>
            <div class="col-md-6">
              <p>
                <strong>Website:</strong>
                <a
                  v-if="overview.profile.website"
                  :href="overview.profile.website"
                  target="_blank"
                >
                  {{ overview.profile.website }}
                </a>
                <span v-else>-</span>
              </p>
              <p>
                <strong>Registered:</strong>
                {{ renderTimestamp(overview.profile.created_at) }}
              </p>
            </div>
          </div>
          <router-link
            to="/company/profile"
            class="btn btn-outline-primary btn-sm"
            >Edit Profile</router-link
          >
        </div>
      </div>

      <div class="d-flex justify-content-between align-items-center mb-3">
        <h5 class="mb-0">Recent Drives</h5>
        <router-link to="/company/drives" class="btn btn-primary btn-sm">
          View All Drives
        </router-link>
      </div>

      <div v-if="driveList.length === 0" class="text-muted text-center py-3">
        No placement drives created yet.
        <router-link v-if="overview.approved" to="/company/drives"
          >Create one now</router-link
        >
      </div>

      <div class="row g-3" v-if="driveList.length">
        <div
          class="col-md-6"
          v-for="drv in driveList.slice(0, 4)"
          :key="drv.id"
        >
          <div class="card h-100">
            <div class="card-body">
              <div class="d-flex justify-content-between align-items-start">
                <h6 class="card-title mb-1">{{ drv.job_title }}</h6>
                <span class="badge" :class="driveTag(drv.status)">{{
                  drv.status
                }}</span>
              </div>
              <p class="text-muted small mb-2">
                {{ drv.location || "Location not specified" }}
              </p>
              <p class="small mb-2">
                <span class="me-3"
                  >Package: {{ drv.salary_package || "-" }}</span
                >
                <span
                  >Deadline:
                  {{ renderTimestamp(drv.application_deadline) }}</span
                >
              </p>
              <div class="d-flex justify-content-between align-items-center">
                <span class="badge bg-info"
                  >{{ drv.application_count }} application(s)</span
                >
                <router-link
                  v-if="drv.application_count > 0"
                  :to="`/company/drives/${drv.id}/applications`"
                  class="btn btn-outline-primary btn-sm"
                >
                  View Applicants
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "CompanyDashboard",
  data() {
    return {
      overview: null,
      driveList: [],
      busy: false,
      errText: "",
    };
  },
  mounted() {
    this.grabInitialData();
  },
  methods: {
    async grabInitialData() {
      this.busy = true;
      try {
        const [homeRes, drivesRes] = await Promise.all([
          api.get("/company/dashboard"),
          api.get("/company/drives"),
        ]);
        this.overview = homeRes.data.data;
        this.driveList = drivesRes.data.data;
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to load dashboard";
      } finally {
        this.busy = false;
      }
    },
    driveTag(val) {
      if (val === "approved") return "bg-success";
      if (val === "rejected") return "bg-danger";
      if (val === "closed") return "bg-secondary";
      return "bg-warning text-dark";
    },
    renderTimestamp(iso) {
      if (!iso) return "-";
      return new Date(iso).toLocaleDateString("en-IN", {
        year: "numeric",
        month: "short",
        day: "numeric",
      });
    },
  },
};
</script>
