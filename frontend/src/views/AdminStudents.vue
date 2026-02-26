<template>
  <div>
    <h2 class="mb-4">Manage Students</h2>

    <div v-if="errText" class="alert alert-danger alert-dismissible fade show">
      {{ errText }}
      <button type="button" class="btn-close" @click="errText = ''"></button>
    </div>

    <div v-if="notice" class="alert alert-success alert-dismissible fade show">
      {{ notice }}
      <button type="button" class="btn-close" @click="notice = ''"></button>
    </div>

    <div class="mb-3">
      <input
        type="text"
        class="form-control"
        v-model="filterText"
        placeholder="Search by name or branch..."
      />
    </div>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div
      v-if="!busy && visibleRows.length === 0"
      class="text-muted text-center py-4"
    >
      No students found.
    </div>

    <div class="table-responsive" v-if="!busy && visibleRows.length">
      <table class="table table-bordered table-hover align-middle">
        <thead class="table-dark">
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Email</th>
            <th>Branch</th>
            <th>CGPA</th>
            <th>Year</th>
            <th>Status</th>
            <th>Blacklisted</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in visibleRows" :key="row.id">
            <td>{{ row.id }}</td>
            <td>{{ row.name }}</td>
            <td>{{ row.email }}</td>
            <td>{{ row.branch || "-" }}</td>
            <td>{{ row.cgpa }}</td>
            <td>{{ row.year }}</td>
            <td>
              <span
                class="badge"
                :class="row.is_active ? 'bg-success' : 'bg-secondary'"
              >
                {{ row.is_active ? "Active" : "Inactive" }}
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
              <button
                class="btn btn-sm"
                :class="row.is_active ? 'btn-warning' : 'btn-success'"
                @click="toggleStatus(row.id)"
              >
                {{ row.is_active ? "Deactivate" : "Activate" }}
              </button>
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
  name: "AdminStudents",
  data() {
    return {
      records: [],
      filterText: "",
      busy: false,
      errText: "",
      notice: "",
    };
  },
  computed: {
    visibleRows() {
      if (!this.filterText.trim()) return this.records;
      const needle = this.filterText.toLowerCase();
      return this.records.filter(
        (s) =>
          (s.name && s.name.toLowerCase().includes(needle)) ||
          (s.branch && s.branch.toLowerCase().includes(needle)) ||
          (s.email && s.email.toLowerCase().includes(needle)),
      );
    },
  },
  mounted() {
    this.loadStudents();
  },
  methods: {
    async loadStudents() {
      this.busy = true;
      try {
        const res = await api.get("/admin/students");
        this.records = res.data.data;
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to load students";
      } finally {
        this.busy = false;
      }
    },
    async toggleStatus(id) {
      try {
        const res = await api.put(`/admin/students/${id}/deactivate`);
        this.notice = res.data.message;
        this.loadStudents();
      } catch (err) {
        this.errText = err.response?.data?.message || "action failed";
      }
    },
  },
};
</script>
