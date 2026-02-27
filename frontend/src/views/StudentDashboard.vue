<template>
  <div>
    <h2 class="mb-4">Student Dashboard</h2>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-if="errText" class="alert alert-danger alert-dismissible fade show">
      {{ errText }}
      <button type="button" class="btn-close" @click="errText = ''"></button>
    </div>

    <div v-if="!busy && overview">
      <div class="row g-3 mb-4">
        <div class="col-md-3">
          <div class="card border-primary h-100">
            <div class="card-body text-center">
              <h6 class="card-title text-muted">Total Applied</h6>
              <h2 class="text-primary">{{ overview.total_applied }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card border-warning h-100">
            <div class="card-body text-center">
              <h6 class="card-title text-muted">Pending</h6>
              <h2 class="text-warning">{{ overview.pending }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card border-info h-100">
            <div class="card-body text-center">
              <h6 class="card-title text-muted">Shortlisted</h6>
              <h2 class="text-info">{{ overview.shortlisted }}</h2>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card border-success h-100">
            <div class="card-body text-center">
              <h6 class="card-title text-muted">Selected</h6>
              <h2 class="text-success">{{ overview.selected }}</h2>
            </div>
          </div>
        </div>
      </div>

      <div class="row g-3 mb-4">
        <div class="col-md-4">
          <div class="card shadow-sm h-100">
            <div class="card-body">
              <h5 class="card-title">Profile</h5>
              <ul class="list-unstyled mb-3">
                <li class="mb-1">
                  <strong>Name:</strong> {{ overview.profile.name }}
                </li>
                <li class="mb-1">
                  <strong>Branch:</strong>
                  {{ overview.profile.branch || "-" }}
                </li>
                <li class="mb-1">
                  <strong>CGPA:</strong> {{ overview.profile.cgpa }}
                </li>
                <li class="mb-1">
                  <strong>Year:</strong> {{ overview.profile.year }}
                </li>
                <li class="mb-1">
                  <strong>Resume:</strong>
                  <span
                    :class="
                      overview.profile.resume_path
                        ? 'text-success'
                        : 'text-danger'
                    "
                  >
                    {{
                      overview.profile.resume_path ? "Uploaded" : "Not uploaded"
                    }}
                  </span>
                </li>
              </ul>
              <router-link
                to="/student/profile"
                class="btn btn-outline-primary btn-sm"
              >
                Edit Profile
              </router-link>
            </div>
          </div>
        </div>

        <div class="col-md-8">
          <div class="card shadow-sm h-100">
            <div class="card-body">
              <h5 class="card-title">Quick Links</h5>
              <div class="row g-2">
                <div class="col-md-6">
                  <router-link
                    to="/student/drives"
                    class="btn btn-primary w-100 py-3"
                  >
                    Browse Placement Drives
                  </router-link>
                </div>
                <div class="col-md-6">
                  <router-link
                    to="/student/applications"
                    class="btn btn-outline-primary w-100 py-3"
                  >
                    My Applications
                  </router-link>
                </div>
                <div class="col-md-6">
                  <router-link
                    to="/student/history"
                    class="btn btn-outline-secondary w-100 py-3"
                  >
                    Placement History
                  </router-link>
                </div>
                <div class="col-md-6">
                  <button
                    class="btn btn-outline-success w-100 py-3"
                    @click="requestCsvExport"
                    :disabled="csvBusy"
                  >
                    <span
                      v-if="csvBusy"
                      class="spinner-border spinner-border-sm me-1"
                    ></span>
                    {{ csvBusy ? "Exporting..." : "Export Applications CSV" }}
                  </button>
                </div>
              </div>
              <div v-if="csvNotice" class="alert alert-info mt-3 mb-0">
                {{ csvNotice }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h5 class="card-title mb-0">Recent Applications</h5>
            <router-link
              to="/student/applications"
              class="btn btn-outline-primary btn-sm"
              >View All</router-link
            >
          </div>

          <div
            v-if="latestApps.length === 0"
            class="text-muted text-center py-3"
          >
            No applications yet. Browse drives to get started.
          </div>

          <div class="table-responsive" v-if="latestApps.length">
            <table class="table table-bordered table-hover align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th>Company</th>
                  <th>Drive</th>
                  <th>Applied On</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="row in latestApps" :key="row.id">
                  <td>{{ row.company_name }}</td>
                  <td>{{ row.drive_title }}</td>
                  <td>{{ renderTimestamp(row.application_date) }}</td>
                  <td>
                    <span class="badge" :class="tagColorFor(row.status)">
                      {{ row.status }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "StudentDashboard",
  data() {
    return {
      overview: null,
      latestApps: [],
      busy: false,
      errText: "",
      csvBusy: false,
      csvNotice: "",
    };
  },
  mounted() {
    this.grabInitialData();
  },
  methods: {
    async grabInitialData() {
      this.busy = true;
      try {
        const [homeRes, appsRes] = await Promise.all([
          api.get("/student/dashboard"),
          api.get("/student/applications"),
        ]);
        this.overview = homeRes.data.data;
        this.latestApps = (appsRes.data.data || []).slice(0, 5);
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to load dashboard";
      } finally {
        this.busy = false;
      }
    },
    async requestCsvExport() {
      this.csvBusy = true;
      this.csvNotice = "";
      try {
        const res = await api.post("/student/export");
        this.csvNotice = res.data.message || "export started, check your email";
      } catch (err) {
        this.csvNotice = err.response?.data?.message || "export failed";
      } finally {
        this.csvBusy = false;
      }
    },
    tagColorFor(status) {
      if (status === "selected") return "bg-success";
      if (status === "shortlisted") return "bg-primary";
      if (status === "rejected") return "bg-danger";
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
