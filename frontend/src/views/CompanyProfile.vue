<template>
  <div>
    <h2 class="mb-4">Company Profile</h2>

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

    <div v-if="!busy && profileData" class="row">
      <div class="col-md-8">
        <div class="card shadow-sm">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h5 class="card-title mb-0">Profile Details</h5>
              <span
                class="badge"
                :class="approvalTag(profileData.approval_status)"
              >
                {{ profileData.approval_status }}
              </span>
            </div>

            <form @submit.prevent="saveChanges">
              <div class="mb-3">
                <label for="orgName" class="form-label">Company Name</label>
                <input
                  type="text"
                  class="form-control"
                  id="orgName"
                  v-model="formFields.company_name"
                  required
                />
              </div>

              <div class="mb-3">
                <label for="sector" class="form-label">Industry</label>
                <input
                  type="text"
                  class="form-control"
                  id="sector"
                  v-model="formFields.industry"
                  placeholder="e.g. IT, Finance, Healthcare"
                />
              </div>

              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="hrInfo" class="form-label">HR Contact</label>
                  <input
                    type="text"
                    class="form-control"
                    id="hrInfo"
                    v-model="formFields.hr_contact"
                    placeholder="HR email or phone"
                  />
                </div>
                <div class="col-md-6 mb-3">
                  <label for="siteUrl" class="form-label">Website</label>
                  <input
                    type="url"
                    class="form-control"
                    id="siteUrl"
                    v-model="formFields.website"
                    placeholder="https://example.com"
                  />
                </div>
              </div>

              <div class="mb-3">
                <label for="aboutUs" class="form-label">Description</label>
                <textarea
                  class="form-control"
                  id="aboutUs"
                  v-model="formFields.description"
                  rows="4"
                  placeholder="Brief company description"
                ></textarea>
              </div>

              <div class="mb-3">
                <label class="form-label">Email</label>
                <input
                  type="email"
                  class="form-control"
                  :value="profileData.email"
                  disabled
                />
                <small class="text-muted">Email cannot be changed</small>
              </div>

              <button
                type="submit"
                class="btn btn-primary"
                :disabled="submitting"
              >
                <span
                  v-if="submitting"
                  class="spinner-border spinner-border-sm me-1"
                ></span>
                {{ submitting ? "Saving..." : "Save Changes" }}
              </button>
            </form>
          </div>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card shadow-sm mb-3">
          <div class="card-body">
            <h6 class="card-title">Status</h6>
            <ul class="list-unstyled mb-0">
              <li class="mb-2">
                <strong>Approval:</strong>
                <span
                  class="badge ms-1"
                  :class="approvalTag(profileData.approval_status)"
                >
                  {{ profileData.approval_status }}
                </span>
              </li>
              <li class="mb-2">
                <strong>Blacklisted:</strong>
                <span
                  class="badge ms-1"
                  :class="
                    profileData.is_blacklisted ? 'bg-danger' : 'bg-secondary'
                  "
                >
                  {{ profileData.is_blacklisted ? "Yes" : "No" }}
                </span>
              </li>
              <li>
                <strong>Registered:</strong>
                <span class="ms-1">{{
                  renderTimestamp(profileData.created_at)
                }}</span>
              </li>
            </ul>
          </div>
        </div>

        <div class="card shadow-sm">
          <div class="card-body">
            <h6 class="card-title">Quick Links</h6>
            <div class="d-grid gap-2">
              <router-link
                to="/company/drives"
                class="btn btn-outline-primary btn-sm"
              >
                My Drives
              </router-link>
              <router-link
                to="/company/dashboard"
                class="btn btn-outline-secondary btn-sm"
              >
                Dashboard
              </router-link>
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
  name: "CompanyProfile",
  data() {
    return {
      profileData: null,
      formFields: {
        company_name: "",
        industry: "",
        hr_contact: "",
        website: "",
        description: "",
      },
      busy: false,
      submitting: false,
      errText: "",
      notice: "",
    };
  },
  mounted() {
    this.loadProfile();
  },
  methods: {
    async loadProfile() {
      this.busy = true;
      try {
        const res = await api.get("/company/profile");
        this.profileData = res.data.data;
        this.formFields.company_name = this.profileData.company_name;
        this.formFields.industry = this.profileData.industry || "";
        this.formFields.hr_contact = this.profileData.hr_contact || "";
        this.formFields.website = this.profileData.website || "";
        this.formFields.description = this.profileData.description || "";
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to load profile";
      } finally {
        this.busy = false;
      }
    },
    async saveChanges() {
      this.submitting = true;
      this.errText = "";
      this.notice = "";
      try {
        const res = await api.put("/company/profile", this.formFields);
        this.profileData = { ...this.profileData, ...res.data.data };
        this.notice = "profile updated successfully";
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to update profile";
      } finally {
        this.submitting = false;
      }
    },
    approvalTag(val) {
      if (val === "approved") return "bg-success";
      if (val === "rejected") return "bg-danger";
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
