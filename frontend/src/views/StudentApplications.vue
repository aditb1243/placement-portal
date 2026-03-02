<template>
  <div>
    <h2 class="mb-4">My Applications</h2>

    <div v-if="errText" class="alert alert-danger alert-dismissible fade show">
      {{ errText }}
      <button type="button" class="btn-close" @click="errText = ''"></button>
    </div>

    <div class="row mb-3">
      <div class="col-md-4">
        <input
          type="text"
          class="form-control"
          v-model="filterText"
          placeholder="Search by company or drive title..."
        />
      </div>
      <div class="col-md-3">
        <select class="form-select" v-model="activeStatus">
          <option value="">All Statuses</option>
          <option value="applied">Applied</option>
          <option value="shortlisted">Shortlisted</option>
          <option value="selected">Selected</option>
          <option value="rejected">Rejected</option>
        </select>
      </div>
      <div class="col-md-5 text-end">
        <span class="text-muted mt-2 d-inline-block">
          Showing {{ visibleRows.length }} of
          {{ records.length }} application(s)
        </span>
      </div>
    </div>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div
      v-if="!busy && visibleRows.length === 0"
      class="text-muted text-center py-5"
    >
      <p class="mb-2">No applications found.</p>
      <router-link to="/student/drives" class="btn btn-primary btn-sm">
        Browse Placement Drives
      </router-link>
    </div>

    <div class="table-responsive" v-if="!busy && visibleRows.length">
      <table class="table table-bordered table-hover align-middle">
        <thead class="table-dark">
          <tr>
            <th>#</th>
            <th>Company</th>
            <th>Drive Title</th>
            <th>Applied On</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, idx) in visibleRows" :key="row.id">
            <td>{{ idx + 1 }}</td>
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

    <div class="row mt-4" v-if="!busy && records.length">
      <div class="col-md-3">
        <div class="card border-warning">
          <div class="card-body text-center py-2">
            <small class="text-muted">Applied</small>
            <h5 class="mb-0 text-warning">{{ tally("applied") }}</h5>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card border-primary">
          <div class="card-body text-center py-2">
            <small class="text-muted">Shortlisted</small>
            <h5 class="mb-0 text-primary">{{ tally("shortlisted") }}</h5>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card border-success">
          <div class="card-body text-center py-2">
            <small class="text-muted">Selected</small>
            <h5 class="mb-0 text-success">{{ tally("selected") }}</h5>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card border-danger">
          <div class="card-body text-center py-2">
            <small class="text-muted">Rejected</small>
            <h5 class="mb-0 text-danger">{{ tally("rejected") }}</h5>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "StudentApplications",
  data() {
    return {
      records: [],
      filterText: "",
      activeStatus: "",
      busy: false,
      errText: "",
    };
  },
  computed: {
    visibleRows() {
      let pool = this.records;
      if (this.activeStatus) {
        pool = pool.filter((r) => r.status === this.activeStatus);
      }
      if (this.filterText.trim()) {
        const needle = this.filterText.toLowerCase();
        pool = pool.filter(
          (r) =>
            (r.company_name && r.company_name.toLowerCase().includes(needle)) ||
            (r.drive_title && r.drive_title.toLowerCase().includes(needle)),
        );
      }
      return pool;
    },
  },
  mounted() {
    this.pullApplications();
  },
  methods: {
    async pullApplications() {
      this.busy = true;
      try {
        const res = await api.get("/student/applications");
        this.records = res.data.data || [];
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to load applications";
      } finally {
        this.busy = false;
      }
    },
    tally(status) {
      return this.records.filter((r) => r.status === status).length;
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
