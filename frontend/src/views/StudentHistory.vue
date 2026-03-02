<template>
  <div>
    <h2 class="mb-4">Placement History</h2>

    <div v-if="errText" class="alert alert-danger alert-dismissible fade show">
      {{ errText }}
      <button type="button" class="btn-close" @click="errText = ''"></button>
    </div>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div
      v-if="!busy && records.length === 0"
      class="text-muted text-center py-5"
    >
      <p class="mb-2">No placement history yet.</p>
      <p class="small">
        Your selected and rejected applications will appear here.
      </p>
      <router-link to="/student/drives" class="btn btn-primary btn-sm">
        Browse Placement Drives
      </router-link>
    </div>

    <div class="row mb-3" v-if="!busy && records.length">
      <div class="col-md-3">
        <div class="card border-success mb-3">
          <div class="card-body text-center py-2">
            <small class="text-muted">Selected</small>
            <h4 class="mb-0 text-success">{{ placedCount }}</h4>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card border-danger mb-3">
          <div class="card-body text-center py-2">
            <small class="text-muted">Rejected</small>
            <h4 class="mb-0 text-danger">{{ turnedDownCount }}</h4>
          </div>
        </div>
      </div>
      <div class="col-md-6">
        <div class="row h-100">
          <div class="col-md-6 mb-3">
            <select class="form-select h-100" v-model="activeStatus">
              <option value="">All Results</option>
              <option value="selected">Selected</option>
              <option value="rejected">Rejected</option>
            </select>
          </div>
          <div class="col-md-6 mb-3">
            <input
              type="text"
              class="form-control h-100"
              v-model="filterText"
              placeholder="Search company or drive..."
            />
          </div>
        </div>
      </div>
    </div>

    <div class="table-responsive" v-if="!busy && visibleRows.length">
      <table class="table table-bordered table-hover align-middle">
        <thead class="table-dark">
          <tr>
            <th>#</th>
            <th>Company</th>
            <th>Drive Title</th>
            <th>Applied On</th>
            <th>Result</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, idx) in visibleRows" :key="row.id">
            <td>{{ idx + 1 }}</td>
            <td>{{ row.company_name }}</td>
            <td>{{ row.drive_title }}</td>
            <td>{{ renderTimestamp(row.application_date) }}</td>
            <td>
              <span
                class="badge"
                :class="row.status === 'selected' ? 'bg-success' : 'bg-danger'"
              >
                {{ row.status }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
      <p class="text-muted small">
        Showing {{ visibleRows.length }} of {{ records.length }} result(s)
      </p>
    </div>

    <div
      v-if="!busy && records.length && visibleRows.length === 0"
      class="text-muted text-center py-4"
    >
      No results match your filters.
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "StudentHistory",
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
    placedCount() {
      return this.records.filter((r) => r.status === "selected").length;
    },
    turnedDownCount() {
      return this.records.filter((r) => r.status === "rejected").length;
    },
  },
  mounted() {
    this.loadHistory();
  },
  methods: {
    async loadHistory() {
      this.busy = true;
      try {
        const res = await api.get("/student/history");
        this.records = res.data.data || [];
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to load history";
      } finally {
        this.busy = false;
      }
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
