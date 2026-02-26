<template>
  <div>
    <h2 class="mb-4">Admin Dashboard</h2>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-if="errText" class="alert alert-danger">{{ errText }}</div>

    <div v-if="triggerMsg" class="alert alert-info alert-dismissible fade show">
      {{ triggerMsg }}
      <button type="button" class="btn-close" @click="triggerMsg = ''"></button>
    </div>

    <div class="row g-3 mb-4" v-if="numbers">
      <div class="col-md-3">
        <div class="card border-primary h-100">
          <div class="card-body text-center">
            <h5 class="card-title text-muted">Total Students</h5>
            <h2 class="text-primary">{{ numbers.total_students }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card border-success h-100">
          <div class="card-body text-center">
            <h5 class="card-title text-muted">Total Companies</h5>
            <h2 class="text-success">{{ numbers.total_companies }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card border-info h-100">
          <div class="card-body text-center">
            <h5 class="card-title text-muted">Total Drives</h5>
            <h2 class="text-info">{{ numbers.total_drives }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card border-secondary h-100">
          <div class="card-body text-center">
            <h5 class="card-title text-muted">Total Applications</h5>
            <h2 class="text-secondary">{{ numbers.total_applications }}</h2>
          </div>
        </div>
      </div>
    </div>

    <div class="row g-3" v-if="numbers">
      <div class="col-md-4">
        <div class="card border-warning h-100">
          <div class="card-body text-center">
            <h5 class="card-title text-muted">Pending Companies</h5>
            <h2 class="text-warning">{{ numbers.pending_companies }}</h2>
            <router-link
              to="/admin/companies"
              class="btn btn-outline-warning btn-sm mt-2"
              >Review</router-link
            >
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card border-warning h-100">
          <div class="card-body text-center">
            <h5 class="card-title text-muted">Pending Drives</h5>
            <h2 class="text-warning">{{ numbers.pending_drives }}</h2>
            <router-link
              to="/admin/drives"
              class="btn btn-outline-warning btn-sm mt-2"
              >Review</router-link
            >
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card border-success h-100">
          <div class="card-body text-center">
            <h5 class="card-title text-muted">Students Selected</h5>
            <h2 class="text-success">{{ numbers.selected_students }}</h2>
          </div>
        </div>
      </div>
    </div>

    <div class="card mt-4">
      <div class="card-body">
        <h5 class="card-title">Background Jobs (Demo)</h5>
        <p class="text-muted small mb-3">
          Manually trigger scheduled celery tasks for demonstration purposes.
          Emails will be sent via MailHog.
        </p>
        <div class="d-flex gap-2 flex-wrap">
          <button
            class="btn btn-outline-primary"
            @click="fireReminders"
            :disabled="firingReminders"
          >
            <span
              v-if="firingReminders"
              class="spinner-border spinner-border-sm me-1"
            ></span>
            {{ firingReminders ? "Sending..." : "Send Daily Reminders" }}
          </button>
          <button
            class="btn btn-outline-dark"
            @click="fireReport"
            :disabled="firingReport"
          >
            <span
              v-if="firingReport"
              class="spinner-border spinner-border-sm me-1"
            ></span>
            {{ firingReport ? "Generating..." : "Generate Monthly Report" }}
          </button>
        </div>
      </div>
    </div>

    <div class="card mt-4">
      <div class="card-body">
        <h5 class="card-title">Search</h5>
        <div class="input-group">
          <input
            type="text"
            class="form-control"
            v-model="queryText"
            placeholder="Search students, companies, drives..."
            @keyup.enter="runSearch"
          />
          <button
            class="btn btn-primary"
            @click="runSearch"
            :disabled="!queryText.trim()"
          >
            Search
          </button>
        </div>
      </div>
    </div>

    <div v-if="searchData" class="mt-4">
      <h5>Search Results</h5>

      <div v-if="searchData.students.length" class="mb-3">
        <h6 class="text-muted">Students ({{ searchData.students.length }})</h6>
        <table class="table table-sm table-bordered">
          <thead class="table-light">
            <tr>
              <th>Name</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Year</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in searchData.students" :key="s.id">
              <td>{{ s.name }}</td>
              <td>{{ s.branch }}</td>
              <td>{{ s.cgpa }}</td>
              <td>{{ s.year }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="searchData.companies.length" class="mb-3">
        <h6 class="text-muted">
          Companies ({{ searchData.companies.length }})
        </h6>
        <table class="table table-sm table-bordered">
          <thead class="table-light">
            <tr>
              <th>Company</th>
              <th>Industry</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in searchData.companies" :key="c.id">
              <td>{{ c.company_name }}</td>
              <td>{{ c.industry }}</td>
              <td>
                <span class="badge" :class="approvalTag(c.approval_status)">
                  {{ c.approval_status }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="searchData.drives.length" class="mb-3">
        <h6 class="text-muted">Drives ({{ searchData.drives.length }})</h6>
        <table class="table table-sm table-bordered">
          <thead class="table-light">
            <tr>
              <th>Title</th>
              <th>Company</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="d in searchData.drives" :key="d.id">
              <td>{{ d.job_title }}</td>
              <td>{{ d.company_name }}</td>
              <td>
                <span class="badge" :class="driveTag(d.status)">
                  {{ d.status }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div
        v-if="
          !searchData.students.length &&
          !searchData.companies.length &&
          !searchData.drives.length
        "
        class="text-muted"
      >
        No results found.
      </div>
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "AdminDashboard",
  data() {
    return {
      numbers: null,
      busy: false,
      errText: "",
      queryText: "",
      searchData: null,
      triggerMsg: "",
      firingReminders: false,
      firingReport: false,
    };
  },
  mounted() {
    this.loadOverview();
  },
  methods: {
    async loadOverview() {
      this.busy = true;
      try {
        const res = await api.get("/admin/dashboard");
        this.numbers = res.data.data;
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to load dashboard";
      } finally {
        this.busy = false;
      }
    },
    async runSearch() {
      if (!this.queryText.trim()) return;
      try {
        const res = await api.get("/admin/search", {
          params: { q: this.queryText },
        });
        this.searchData = res.data.data;
      } catch (err) {
        this.errText = err.response?.data?.message || "search failed";
      }
    },
    async fireReminders() {
      this.firingReminders = true;
      this.triggerMsg = "";
      try {
        const res = await api.post("/admin/trigger/reminders");
        this.triggerMsg =
          res.data.message || "daily reminder task queued successfully";
      } catch (err) {
        this.errText =
          err.response?.data?.message || "could not trigger reminders";
      } finally {
        this.firingReminders = false;
      }
    },
    async fireReport() {
      this.firingReport = true;
      this.triggerMsg = "";
      try {
        const res = await api.post("/admin/trigger/report");
        this.triggerMsg =
          res.data.message || "monthly report task queued successfully";
      } catch (err) {
        this.errText =
          err.response?.data?.message || "could not trigger report";
      } finally {
        this.firingReport = false;
      }
    },
    approvalTag(val) {
      if (val === "approved") return "bg-success";
      if (val === "rejected") return "bg-danger";
      return "bg-warning";
    },
    driveTag(val) {
      if (val === "approved") return "bg-success";
      if (val === "closed") return "bg-secondary";
      return "bg-warning";
    },
  },
};
</script>
