<template>
  <div>
    <h2 class="mb-4">All Applications</h2>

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
          placeholder="Search by student, company, or drive..."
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
    </div>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div
      v-if="!busy && visibleRows.length === 0"
      class="text-muted text-center py-4"
    >
      No applications found.
    </div>

    <div class="table-responsive" v-if="!busy && visibleRows.length">
      <table class="table table-bordered table-hover align-middle">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Student</th>
            <th>Company</th>
            <th>Drive</th>
            <th>Applied On</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in visibleRows" :key="row.id">
            <td>{{ row.id }}</td>
            <td>{{ row.student_name }}</td>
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
      <p class="text-muted">Total: {{ visibleRows.length }} application(s)</p>
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "AdminApplications",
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
            (r.student_name && r.student_name.toLowerCase().includes(needle)) ||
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
        const res = await api.get("/admin/applications");
        this.records = res.data.data;
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to load applications";
      } finally {
        this.busy = false;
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
