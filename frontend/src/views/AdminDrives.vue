<template>
  <div>
    <h2 class="mb-4">Manage Placement Drives</h2>

    <div v-if="errText" class="alert alert-danger alert-dismissible fade show">
      {{ errText }}
      <button type="button" class="btn-close" @click="errText = ''"></button>
    </div>

    <div v-if="notice" class="alert alert-success alert-dismissible fade show">
      {{ notice }}
      <button type="button" class="btn-close" @click="notice = ''"></button>
    </div>

    <ul class="nav nav-tabs mb-3">
      <li class="nav-item">
        <a
          class="nav-link"
          :class="{ active: activeTab === '' }"
          href="#"
          @click.prevent="activeTab = ''"
          >All</a
        >
      </li>
      <li class="nav-item">
        <a
          class="nav-link"
          :class="{ active: activeTab === 'pending' }"
          href="#"
          @click.prevent="activeTab = 'pending'"
          >Pending</a
        >
      </li>
      <li class="nav-item">
        <a
          class="nav-link"
          :class="{ active: activeTab === 'approved' }"
          href="#"
          @click.prevent="activeTab = 'approved'"
          >Approved</a
        >
      </li>
      <li class="nav-item">
        <a
          class="nav-link"
          :class="{ active: activeTab === 'rejected' }"
          href="#"
          @click.prevent="activeTab = 'rejected'"
          >Rejected</a
        >
      </li>
      <li class="nav-item">
        <a
          class="nav-link"
          :class="{ active: activeTab === 'closed' }"
          href="#"
          @click.prevent="activeTab = 'closed'"
          >Closed</a
        >
      </li>
    </ul>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div
      v-if="!busy && visibleRows.length === 0"
      class="text-muted text-center py-4"
    >
      No drives found.
    </div>

    <div class="table-responsive" v-if="!busy && visibleRows.length">
      <table class="table table-bordered table-hover align-middle">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Job Title</th>
            <th>Company</th>
            <th>Location</th>
            <th>Package</th>
            <th>Eligibility</th>
            <th>Deadline</th>
            <th>Applications</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in visibleRows" :key="row.id">
            <td>{{ row.id }}</td>
            <td>
              <strong>{{ row.job_title }}</strong>
              <br />
              <small
                class="text-muted text-truncate d-inline-block"
                style="max-width: 200px"
              >
                {{ row.job_description || "-" }}
              </small>
            </td>
            <td>{{ row.company_name }}</td>
            <td>{{ row.location || "-" }}</td>
            <td>{{ row.salary_package || "-" }}</td>
            <td>
              <small>
                Branch: {{ row.eligibility_branch || "Any" }}<br />
                CGPA: {{ row.eligibility_cgpa || "Any" }}<br />
                Year: {{ row.eligibility_year || "Any" }}
              </small>
            </td>
            <td>
              <span
                :class="
                  deadlinePassed(row.application_deadline) ? 'text-danger' : ''
                "
              >
                {{ renderTimestamp(row.application_deadline) }}
              </span>
            </td>
            <td>
              <span class="badge bg-info">{{ row.application_count }}</span>
            </td>
            <td>
              <span class="badge" :class="driveTag(row.status)">
                {{ row.status }}
              </span>
            </td>
            <td>
              <div class="btn-group btn-group-sm">
                <button
                  class="btn btn-success"
                  @click="handleApprove(row.id)"
                  :disabled="row.status === 'approved'"
                  title="Approve"
                >
                  Approve
                </button>
                <button
                  class="btn btn-danger"
                  @click="handleReject(row.id)"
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
  name: "AdminDrives",
  data() {
    return {
      records: [],
      activeTab: "",
      busy: false,
      errText: "",
      notice: "",
    };
  },
  computed: {
    visibleRows() {
      if (!this.activeTab) return this.records;
      return this.records.filter((d) => d.status === this.activeTab);
    },
  },
  mounted() {
    this.loadDrives();
  },
  methods: {
    async loadDrives() {
      this.busy = true;
      try {
        const res = await api.get("/admin/drives");
        this.records = res.data.data;
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to load drives";
      } finally {
        this.busy = false;
      }
    },
    async handleApprove(id) {
      try {
        await api.put(`/admin/drives/${id}/approve`);
        this.notice = "drive approved";
        this.loadDrives();
      } catch (err) {
        this.errText = err.response?.data?.message || "approve failed";
      }
    },
    async handleReject(id) {
      try {
        await api.put(`/admin/drives/${id}/reject`);
        this.notice = "drive rejected";
        this.loadDrives();
      } catch (err) {
        this.errText = err.response?.data?.message || "reject failed";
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
        hour: "2-digit",
        minute: "2-digit",
      });
    },
    deadlinePassed(iso) {
      if (!iso) return false;
      return new Date(iso) < new Date();
    },
  },
};
</script>
