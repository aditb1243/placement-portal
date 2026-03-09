<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="mb-0">Placement Drives</h2>
      <button
        class="btn btn-primary"
        @click="showCreateDialog = true"
        :disabled="!companyApproved"
        :title="
          !companyApproved
            ? 'Company must be approved first'
            : 'Create new drive'
        "
      >
        + Create Drive
      </button>
    </div>

    <div v-if="!companyApproved" class="alert alert-warning">
      Your company must be approved by admin before you can create placement
      drives.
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

    <div
      v-if="!busy && driveList.length === 0"
      class="text-muted text-center py-5"
    >
      No placement drives created yet.
    </div>

    <div class="row g-3" v-if="!busy && driveList.length">
      <div class="col-md-6" v-for="drv in driveList" :key="drv.id">
        <div class="card h-100 shadow-sm">
          <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <h5 class="card-title mb-0">{{ drv.job_title }}</h5>
              <span class="badge" :class="driveTag(drv.status)">{{
                drv.status
              }}</span>
            </div>

            <p class="text-muted small mb-2" v-if="drv.job_description">
              {{
                drv.job_description.length > 120
                  ? drv.job_description.slice(0, 120) + "..."
                  : drv.job_description
              }}
            </p>

            <div class="row mb-2">
              <div class="col-6">
                <small class="text-muted">Location:</small>
                <br />
                <span>{{ drv.location || "-" }}</span>
              </div>
              <div class="col-6">
                <small class="text-muted">Package:</small>
                <br />
                <span>{{ drv.salary_package || "-" }}</span>
              </div>
            </div>

            <div class="mb-2">
              <small class="text-muted">Eligibility:</small>
              <br />
              <span class="badge bg-light text-dark me-1"
                >Branch: {{ drv.eligibility_branch || "Any" }}</span
              >
              <span class="badge bg-light text-dark me-1"
                >CGPA: {{ drv.eligibility_cgpa || "Any" }}</span
              >
              <span class="badge bg-light text-dark"
                >Year: {{ drv.eligibility_year || "Any" }}</span
              >
            </div>

            <div class="mb-3">
              <small class="text-muted">Deadline:</small>
              <span
                class="ms-1"
                :class="
                  deadlinePassed(drv.application_deadline)
                    ? 'text-danger fw-bold'
                    : ''
                "
              >
                {{ renderTimestamp(drv.application_deadline) }}
              </span>
            </div>

            <div class="d-flex justify-content-between align-items-center">
              <span class="badge bg-info"
                >{{ drv.application_count }} application(s)</span
              >
              <div class="btn-group btn-group-sm">
                <router-link
                  v-if="drv.application_count > 0"
                  :to="`/company/drives/${drv.id}/applications`"
                  class="btn btn-outline-primary"
                >
                  Applicants
                </router-link>
                <button
                  class="btn btn-outline-secondary"
                  @click="openEditDialog(drv)"
                  :disabled="drv.status === 'closed'"
                >
                  Edit
                </button>
                <button
                  class="btn btn-outline-danger"
                  @click="terminateDrive(drv.id)"
                  :disabled="drv.status === 'closed'"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div
      class="modal fade show d-block"
      tabindex="-1"
      v-if="showCreateDialog || showEditDialog"
      style="background: rgba(0, 0, 0, 0.5)"
      @click.self="dismissDialogs"
    >
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              {{ showEditDialog ? "Edit Drive" : "Create Placement Drive" }}
            </h5>
            <button
              type="button"
              class="btn-close"
              @click="dismissDialogs"
            ></button>
          </div>
          <form
            @submit.prevent="showEditDialog ? persistChanges() : persistNew()"
          >
            <div class="modal-body">
              <div class="mb-3">
                <label for="driveTitle" class="form-label">Job Title</label>
                <input
                  type="text"
                  class="form-control"
                  id="driveTitle"
                  v-model="formFields.job_title"
                  required
                  placeholder="e.g. Software Engineer"
                />
              </div>

              <div class="mb-3">
                <label for="driveDesc" class="form-label"
                  >Job Description</label
                >
                <textarea
                  class="form-control"
                  id="driveDesc"
                  v-model="formFields.job_description"
                  rows="3"
                  placeholder="Describe the role, responsibilities, etc."
                ></textarea>
              </div>

              <div class="row">
                <div class="col-md-6 mb-3">
                  <label for="driveLocation" class="form-label">Location</label>
                  <input
                    type="text"
                    class="form-control"
                    id="driveLocation"
                    v-model="formFields.location"
                    placeholder="e.g. Bangalore, Remote"
                  />
                </div>
                <div class="col-md-6 mb-3">
                  <label for="drivePkg" class="form-label"
                    >Salary Package</label
                  >
                  <input
                    type="text"
                    class="form-control"
                    id="drivePkg"
                    v-model="formFields.salary_package"
                    placeholder="e.g. 6-8 LPA"
                  />
                </div>
              </div>

              <h6 class="text-muted mt-2 mb-3">Eligibility Criteria</h6>

              <div class="row">
                <div class="col-md-4 mb-3">
                  <label for="eligBranch" class="form-label">Branch</label>
                  <input
                    type="text"
                    class="form-control"
                    id="eligBranch"
                    v-model="formFields.eligibility_branch"
                    placeholder="e.g. CSE, ECE (leave empty for all)"
                  />
                </div>
                <div class="col-md-4 mb-3">
                  <label for="eligCgpa" class="form-label">Minimum CGPA</label>
                  <input
                    type="number"
                    class="form-control"
                    id="eligCgpa"
                    v-model.number="formFields.eligibility_cgpa"
                    step="0.01"
                    min="0"
                    max="10"
                    placeholder="0 = no minimum"
                  />
                </div>
                <div class="col-md-4 mb-3">
                  <label for="eligYear" class="form-label">Year</label>
                  <select
                    class="form-select"
                    id="eligYear"
                    v-model.number="formFields.eligibility_year"
                  >
                    <option :value="0">Any Year</option>
                    <option :value="1">1st Year</option>
                    <option :value="2">2nd Year</option>
                    <option :value="3">3rd Year</option>
                    <option :value="4">4th Year</option>
                  </select>
                </div>
              </div>

              <div class="mb-3">
                <label class="form-label">Application Deadline</label>
                <div class="d-flex gap-2 align-items-center">
                  <input
                    type="date"
                    class="form-control"
                    v-model="deadlineDate"
                    required
                  />
                  <select
                    class="form-select"
                    v-model.number="deadlineHour"
                    style="max-width: 80px"
                    required
                  >
                    <option v-for="h in 12" :key="h" :value="h">
                      {{ String(h).padStart(2, "0") }}
                    </option>
                  </select>
                  <span class="fw-bold">:</span>
                  <select
                    class="form-select"
                    v-model.number="deadlineMinute"
                    style="max-width: 80px"
                    required
                  >
                    <option v-for="m in 60" :key="m - 1" :value="m - 1">
                      {{ String(m - 1).padStart(2, "0") }}
                    </option>
                  </select>
                  <select
                    class="form-select"
                    v-model="deadlineAmPm"
                    style="max-width: 80px"
                  >
                    <option value="AM">AM</option>
                    <option value="PM">PM</option>
                  </select>
                </div>
              </div>
            </div>
            <div class="modal-footer">
              <button
                type="button"
                class="btn btn-secondary"
                @click="dismissDialogs"
              >
                Cancel
              </button>
              <button
                type="submit"
                class="btn btn-primary"
                :disabled="submitting"
              >
                <span
                  v-if="submitting"
                  class="spinner-border spinner-border-sm me-1"
                ></span>
                {{ showEditDialog ? "Update" : "Create" }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "CompanyDrives",
  data() {
    return {
      driveList: [],
      companyApproved: false,
      busy: false,
      submitting: false,
      errText: "",
      notice: "",
      showCreateDialog: false,
      showEditDialog: false,
      editTargetId: null,
      formFields: {
        job_title: "",
        job_description: "",
        location: "",
        salary_package: "",
        eligibility_branch: "",
        eligibility_cgpa: 0,
        eligibility_year: 4,
        application_deadline: "",
      },
      deadlineDate: "",
      deadlineHour: 12,
      deadlineMinute: 0,
      deadlineAmPm: "AM",
    };
  },
  mounted() {
    this.grabInitialData();
  },
  methods: {
    async grabInitialData() {
      this.busy = true;
      try {
        const [homeRes, drivesRes] = await Promise.all([
          api.get("/company/dashboard"),
          api.get("/company/drives"),
        ]);
        this.companyApproved = homeRes.data.data.approved;
        this.driveList = drivesRes.data.data;
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to load drives";
      } finally {
        this.busy = false;
      }
    },
    clearFormFields() {
      this.formFields = {
        job_title: "",
        job_description: "",
        location: "",
        salary_package: "",
        eligibility_branch: "",
        eligibility_cgpa: 0,
        eligibility_year: 4,
        application_deadline: "",
      };
      this.deadlineDate = "";
      this.deadlineHour = 12;
      this.deadlineMinute = 0;
      this.deadlineAmPm = "AM";
    },
    buildDeadlineISO() {
      if (!this.deadlineDate) return "";
      let hours = this.deadlineHour;
      if (this.deadlineAmPm === "AM") {
        if (hours === 12) hours = 0;
      } else {
        if (hours !== 12) hours += 12;
      }
      const dt = new Date(
        `${this.deadlineDate}T${String(hours).padStart(2, "0")}:${String(this.deadlineMinute).padStart(2, "0")}:00`,
      );
      return dt.toISOString();
    },
    dismissDialogs() {
      this.showCreateDialog = false;
      this.showEditDialog = false;
      this.editTargetId = null;
      this.clearFormFields();
    },
    openEditDialog(drv) {
      this.editTargetId = drv.id;
      this.formFields.job_title = drv.job_title;
      this.formFields.job_description = drv.job_description || "";
      this.formFields.location = drv.location || "";
      this.formFields.salary_package = drv.salary_package || "";
      this.formFields.eligibility_branch = drv.eligibility_branch || "";
      this.formFields.eligibility_cgpa = drv.eligibility_cgpa || 0;
      this.formFields.eligibility_year = drv.eligibility_year || 4;
      if (drv.application_deadline) {
        const dt = new Date(drv.application_deadline);
        const yyyy = dt.getFullYear();
        const mm = String(dt.getMonth() + 1).padStart(2, "0");
        const dd = String(dt.getDate()).padStart(2, "0");
        this.deadlineDate = `${yyyy}-${mm}-${dd}`;
        let hours = dt.getHours();
        this.deadlineMinute = dt.getMinutes();
        this.deadlineAmPm = hours >= 12 ? "PM" : "AM";
        if (hours === 0) hours = 12;
        else if (hours > 12) hours -= 12;
        this.deadlineHour = hours;
      }
      this.showEditDialog = true;
    },
    async persistNew() {
      this.submitting = true;
      this.errText = "";
      try {
        const body = { ...this.formFields };
        const isoDeadline = this.buildDeadlineISO();
        if (isoDeadline) body.application_deadline = isoDeadline;
        await api.post("/company/drives", body);
        this.notice = "drive created, pending admin approval";
        this.dismissDialogs();
        this.grabInitialData();
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to create drive";
      } finally {
        this.submitting = false;
      }
    },
    async persistChanges() {
      this.submitting = true;
      this.errText = "";
      try {
        const body = { ...this.formFields };
        const isoDeadline = this.buildDeadlineISO();
        if (isoDeadline) body.application_deadline = isoDeadline;
        await api.put(`/company/drives/${this.editTargetId}`, body);
        this.notice = "drive updated";
        this.dismissDialogs();
        this.grabInitialData();
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to update drive";
      } finally {
        this.submitting = false;
      }
    },
    async terminateDrive(id) {
      if (!confirm("Are you sure you want to close this drive?")) return;
      try {
        await api.put(`/company/drives/${id}/close`);
        this.notice = "drive closed";
        this.grabInitialData();
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to close drive";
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