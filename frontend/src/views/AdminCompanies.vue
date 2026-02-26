<template>
  <div>
    <h2 class="mb-4">Manage Companies</h2>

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
    </ul>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div
      v-if="!busy && visibleRows.length === 0"
      class="text-muted text-center py-4"
    >
      No companies found.
    </div>

    <div class="table-responsive" v-if="!busy && visibleRows.length">
      <table class="table table-bordered table-hover align-middle">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Company Name</th>
            <th>Industry</th>
            <th>HR Contact</th>
            <th>Website</th>
            <th>Status</th>
            <th>Blacklisted</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in visibleRows" :key="row.id">
            <td>{{ row.id }}</td>
            <td>{{ row.company_name }}</td>
            <td>{{ row.industry || "-" }}</td>
            <td>{{ row.hr_contact || "-" }}</td>
            <td>
              <a
                v-if="row.website"
                :href="row.website"
                target="_blank"
                class="text-truncate d-inline-block"
                style="max-width: 150px"
              >
                {{ row.website }}
              </a>
              <span v-else>-</span>
            </td>
            <td>
              <span class="badge" :class="approvalTag(row.approval_status)">
                {{ row.approval_status }}
              </span>
            </td>
            <td>
              <span
                class="badge"
                :class="row.is_blacklisted ? 'bg-danger' : 'bg-secondary'"
              >
                {{ row.is_blacklisted ? "Yes" : "No" }}
              </span>
            </td>
            <td>
              <div class="btn-group btn-group-sm">
                <button
                  class="btn btn-success"
                  @click="handleApprove(row.id)"
                  :disabled="row.approval_status === 'approved'"
                  title="Approve"
                >
                  Approve
                </button>
                <button
                  class="btn btn-danger"
                  @click="handleReject(row.id)"
                  :disabled="row.approval_status === 'rejected'"
                  title="Reject"
                >
                  Reject
                </button>
                <button
                  class="btn"
                  :class="row.is_blacklisted ? 'btn-outline-dark' : 'btn-dark'"
                  @click="handleBlacklist(row.id)"
                  :title="row.is_blacklisted ? 'Unblacklist' : 'Blacklist'"
                >
                  {{ row.is_blacklisted ? "Unblacklist" : "Blacklist" }}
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
  name: "AdminCompanies",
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
      return this.records.filter((c) => c.approval_status === this.activeTab);
    },
  },
  mounted() {
    this.loadCompanies();
  },
  methods: {
    async loadCompanies() {
      this.busy = true;
      try {
        const res = await api.get("/admin/companies");
        this.records = res.data.data;
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to load companies";
      } finally {
        this.busy = false;
      }
    },
    async handleApprove(id) {
      try {
        await api.put(`/admin/companies/${id}/approve`);
        this.notice = "company approved";
        this.loadCompanies();
      } catch (err) {
        this.errText = err.response?.data?.message || "approve failed";
      }
    },
    async handleReject(id) {
      try {
        await api.put(`/admin/companies/${id}/reject`);
        this.notice = "company rejected";
        this.loadCompanies();
      } catch (err) {
        this.errText = err.response?.data?.message || "reject failed";
      }
    },
    async handleBlacklist(id) {
      try {
        const res = await api.put(`/admin/companies/${id}/blacklist`);
        this.notice = res.data.message;
        this.loadCompanies();
      } catch (err) {
        this.errText = err.response?.data?.message || "blacklist toggle failed";
      }
    },
    approvalTag(val) {
      if (val === "approved") return "bg-success";
      if (val === "rejected") return "bg-danger";
      return "bg-warning text-dark";
    },
  },
};
</script>
