<template>
  <div>
    <h2 class="mb-4">Student Profile</h2>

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
            <h5 class="card-title mb-3">Profile Details</h5>

            <form @submit.prevent="saveChanges">
              <div class="mb-3">
                <label for="fullName" class="form-label">Full Name</label>
                <input
                  type="text"
                  class="form-control"
                  id="fullName"
                  v-model="formFields.name"
                  required
                />
              </div>

              <div class="row">
                <div class="col-md-4 mb-3">
                  <label for="dept" class="form-label">Branch</label>
                  <select
                    class="form-select"
                    id="dept"
                    v-model="formFields.branch"
                    required
                  >
                    <option value="" disabled>Select</option>
                    <option value="CSE">CSE</option>
                    <option value="ECE">ECE</option>
                    <option value="ME">ME</option>
                    <option value="EE">EE</option>
                    <option value="CE">CE</option>
                    <option value="IT">IT</option>
                    <option value="Other">Other</option>
                  </select>
                </div>
                <div class="col-md-4 mb-3">
                  <label for="gpa" class="form-label">CGPA</label>
                  <input
                    type="number"
                    class="form-control"
                    id="gpa"
                    v-model.number="formFields.cgpa"
                    step="0.01"
                    min="0"
                    max="10"
                    required
                  />
                </div>
                <div class="col-md-4 mb-3">
                  <label for="studyYear" class="form-label">Year</label>
                  <select
                    class="form-select"
                    id="studyYear"
                    v-model.number="formFields.year"
                    required
                  >
                    <option value="" disabled>Select</option>
                    <option :value="1">1st Year</option>
                    <option :value="2">2nd Year</option>
                    <option :value="3">3rd Year</option>
                    <option :value="4">4th Year</option>
                  </select>
                </div>
              </div>

              <div class="mb-3">
                <label for="mobile" class="form-label">Phone</label>
                <input
                  type="tel"
                  class="form-control"
                  id="mobile"
                  v-model="formFields.phone"
                  placeholder="Enter phone number"
                />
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
            <h5 class="card-title">Resume</h5>

            <div v-if="profileData.resume_path" class="mb-3">
              <span class="badge bg-success me-1">Uploaded</span>
              <small class="text-muted">{{ profileData.resume_path }}</small>
            </div>
            <div v-else class="mb-3">
              <span class="badge bg-secondary">Not uploaded</span>
            </div>

            <form @submit.prevent="handleResumeUpload">
              <div class="mb-3">
                <label for="resumeFile" class="form-label">Upload Resume</label>
                <input
                  type="file"
                  class="form-control"
                  id="resumeFile"
                  ref="fileInput"
                  accept=".pdf,.doc,.docx"
                  @change="onFileSelect"
                />
                <small class="text-muted"
                  >Accepted: PDF, DOC, DOCX (max 5MB)</small
                >
              </div>

              <button
                type="submit"
                class="btn btn-outline-primary w-100"
                :disabled="!selectedFile || uploadBusy"
              >
                <span
                  v-if="uploadBusy"
                  class="spinner-border spinner-border-sm me-1"
                ></span>
                {{ uploadBusy ? "Uploading..." : "Upload Resume" }}
              </button>
            </form>

            <div
              v-if="uploadNotice"
              class="alert mt-3 mb-0"
              :class="uploadFailed ? 'alert-danger' : 'alert-success'"
            >
              {{ uploadNotice }}
            </div>
          </div>
        </div>

        <div class="card shadow-sm mb-3">
          <div class="card-body">
            <h6 class="card-title">Account Status</h6>
            <ul class="list-unstyled mb-0">
              <li class="mb-2">
                <strong>Active:</strong>
                <span
                  class="badge ms-1"
                  :class="
                    profileData.is_blacklisted ? 'bg-danger' : 'bg-success'
                  "
                >
                  {{ profileData.is_blacklisted ? "Blacklisted" : "Active" }}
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
                to="/student/drives"
                class="btn btn-outline-primary btn-sm"
              >
                Browse Drives
              </router-link>
              <router-link
                to="/student/applications"
                class="btn btn-outline-secondary btn-sm"
              >
                My Applications
              </router-link>
              <router-link
                to="/student/history"
                class="btn btn-outline-info btn-sm"
              >
                Placement History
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
  name: "StudentProfile",
  data() {
    return {
      profileData: null,
      formFields: {
        name: "",
        branch: "",
        cgpa: 0,
        year: 1,
        phone: "",
      },
      selectedFile: null,
      busy: false,
      submitting: false,
      uploadBusy: false,
      errText: "",
      notice: "",
      uploadNotice: "",
      uploadFailed: false,
    };
  },
  mounted() {
    this.loadProfile();
  },
  methods: {
    async loadProfile() {
      this.busy = true;
      try {
        const res = await api.get("/student/profile");
        this.profileData = res.data.data;
        this.formFields.name = this.profileData.name;
        this.formFields.branch = this.profileData.branch || "";
        this.formFields.cgpa = this.profileData.cgpa || 0;
        this.formFields.year = this.profileData.year || 1;
        this.formFields.phone = this.profileData.phone || "";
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
        const res = await api.put("/student/profile", this.formFields);
        this.profileData = { ...this.profileData, ...res.data.data };
        this.notice = "profile updated successfully";
      } catch (err) {
        this.errText =
          err.response?.data?.message || "failed to update profile";
      } finally {
        this.submitting = false;
      }
    },
    onFileSelect(ev) {
      const picked = ev.target.files[0];
      if (!picked) {
        this.selectedFile = null;
        return;
      }
      if (picked.size > 5 * 1024 * 1024) {
        this.uploadNotice = "file size must be under 5MB";
        this.uploadFailed = true;
        this.selectedFile = null;
        this.$refs.fileInput.value = "";
        return;
      }
      this.selectedFile = picked;
      this.uploadNotice = "";
      this.uploadFailed = false;
    },
    async handleResumeUpload() {
      if (!this.selectedFile) return;
      this.uploadBusy = true;
      this.uploadNotice = "";
      this.uploadFailed = false;

      const fd = new FormData();
      fd.append("resume", this.selectedFile);

      try {
        const res = await api.post("/student/profile/resume", fd, {
          headers: { "Content-Type": "multipart/form-data" },
        });
        this.profileData.resume_path = res.data.data.resume_path;
        this.uploadNotice = "resume uploaded successfully";
        this.selectedFile = null;
        this.$refs.fileInput.value = "";
      } catch (err) {
        this.uploadNotice =
          err.response?.data?.message || "failed to upload resume";
        this.uploadFailed = true;
      } finally {
        this.uploadBusy = false;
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
