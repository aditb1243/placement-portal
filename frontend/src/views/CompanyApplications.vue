<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="mb-0">Drive Applications</h2>
      <router-link
        to="/company/drives"
        class="btn btn-outline-secondary btn-sm"
      >
        Back to Drives
      </router-link>
    </div>

    <div v-if="errText" class="alert alert-danger alert-dismissible fade show">
      {{ errText }}
      <button type="button" class="btn-close" @click="errText = ''"></button>
    </div>

    <div v-if="notice" class="alert alert-success alert-dismissible fade show">
      {{ notice }}
      <button type="button" class="btn-close" @click="notice = ''"></button>
    </div>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div class="row mb-3" v-if="!busy">
      <div class="col-md-4">
        <input
          type="text"
          class="form-control"
          v-model="filterText"
          placeholder="Search by student name..."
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
        <span class="text-muted"
          >Total: {{ visibleRows.length }} applicant(s)</span
        >
      </div>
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
            <th>Student Name</th>
            <th>Email</th>
            <th>Branch</th>
            <th>CGPA</th>
            <th>Year</th>
            <th>Resume</th>
            <th>Applied On</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in visibleRows" :key="row.id">
            <td>{{ row.id }}</td>
            <td>{{ row.student_name }}</td>
            <td>{{ row.student_email || "-" }}</td>
            <td>{{ row.student_branch || "-" }}</td>
            <td>{{ row.student_cgpa != null ? row.student_cgpa : "-" }}</td>
            <td>{{ row.student_year || "-" }}</td>
            <td>
              <button
                v-if="row.student_resume_path"
                class="btn btn-sm btn-outline-info"
                @click="openResume(row.student_resume_path)"
                :disabled="resumeLoading === row.id"
                title="View Resume"
              >
                <span
                  v-if="resumeLoading === row.id"
                  class="spinner-border spinner-border-sm me-1"
                ></span>
                View
              </button>
              <span v-else class="text-muted">-</span>
            </td>
            <td>{{ renderTimestamp(row.application_date) }}</td>
            <td>
              <span class="badge" :class="tagColorFor(row.status)">
                {{ row.status }}
              </span>
            </td>
            <td>
              <div class="btn-group btn-group-sm">
                <button
                  class="btn btn-primary"
                  @click="changeStatus(row.id, 'shortlist')"
                  :disabled="
                    row.status === 'shortlisted' || row.status === 'selected'
                  "
                  title="Shortlist"
                >
                  Shortlist
                </button>
                <button
                  class="btn btn-success"
                  @click="changeStatus(row.id, 'select')"
                  :disabled="row.status === 'selected'"
                  title="Select"
                >
                  Select
                </button>
                <button
                  class="btn btn-danger"
                  @click="changeStatus(row.id, 'reject')"
                  :disabled="row.status === 'rejected'"
                  title="Reject"
                >
                  Reject
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "CompanyApplications",
  data() {
    return {
      entries: [],
      filterText: "",
      activeStatus: "",
      busy: false,
      errText: "",
      notice: "",
      resumeLoading: null,
    };
  },
  computed: {
    driveId() {
      return this.$route.params.id;
    },
    visibleRows() {
      let pool = this.entries;
      if (this.activeStatus) {
        pool = pool.filter((r) => r.status === this.activeStatus);
      }
      if (this.filterText.trim()) {
        const needle = this.filterText.toLowerCase();
        pool = pool.filter(
          (r) =>
            (r.student_name && r.student_name.toLowerCase().includes(needle)) ||
            (r.student_email && r.student_email.toLowerCase().includes(needle)),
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
        const res = await api.get(
          `/company/drives/${this.driveId}/applications`,
        );
        this.entries = res.data.data;
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to load applications";
      } finally {
        this.busy = false;
      }
    },
    async changeStatus(appId, action) {
      this.errText = "";
      this.notice = "";
      try {
        const res = await api.put(`/company/applications/${appId}/${action}`);
        this.notice = res.data.message || `application ${action}ed`;
        this.pullApplications();
      } catch (err) {
        this.errText =
          err.response?.data?.message || `failed to ${action} application`;
      }
    },
    async openResume(filePath) {
      if (!filePath) return;
      this.resumeLoading = true;
      try {
        const res = await api.get(`/company/resume/${filePath}`, {
          responseType: "blob",
        });
        const blobUrl = URL.createObjectURL(res.data);
        window.open(blobUrl, "_blank");
        setTimeout(() => URL.revokeObjectURL(blobUrl), 60000);
      } catch (err) {
        this.errText = "could not load resume file";
      } finally {
        this.resumeLoading = null;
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
