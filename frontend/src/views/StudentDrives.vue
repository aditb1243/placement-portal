<template>
  <div>
    <h2 class="mb-4">Placement Drives</h2>

    <div v-if="errText" class="alert alert-danger alert-dismissible fade show">
      {{ errText }}
      <button type="button" class="btn-close" @click="errText = ''"></button>
    </div>

    <div v-if="notice" class="alert alert-success alert-dismissible fade show">
      {{ notice }}
      <button type="button" class="btn-close" @click="notice = ''"></button>
    </div>

    <div class="row mb-4">
      <div class="col-md-5">
        <input
          type="text"
          class="form-control"
          v-model="keyword"
          placeholder="Search by job title or description..."
          @input="loadDrives"
        />
      </div>
      <div class="col-md-3">
        <select class="form-select" v-model="branchPick" @change="loadDrives">
          <option value="">All Branches</option>
          <option value="CSE">CSE</option>
          <option value="ECE">ECE</option>
          <option value="ME">ME</option>
          <option value="EE">EE</option>
          <option value="CE">CE</option>
          <option value="IT">IT</option>
        </select>
      </div>
      <div class="col-md-4">
        <div class="form-check form-switch mt-2">
          <input
            class="form-check-input"
            type="checkbox"
            id="onlyEligible"
            v-model="showEligibleOnly"
          />
          <label class="form-check-label" for="onlyEligible"
            >Show eligible only</label
          >
        </div>
      </div>
    </div>

    <div v-if="busy" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div
      v-if="!busy && visibleCards.length === 0"
      class="text-muted text-center py-5"
    >
      No placement drives found matching your criteria.
    </div>

    <div class="row g-3" v-if="!busy && visibleCards.length">
      <div class="col-md-6 col-lg-4" v-for="drv in visibleCards" :key="drv.id">
        <div
          class="card h-100 shadow-sm"
          :class="{
            'border-danger': !drv.eligible,
            'border-success': drv.eligible && !drv.already_applied,
          }"
        >
          <div class="card-body d-flex flex-column">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <h5 class="card-title mb-0">{{ drv.job_title }}</h5>
              <span class="badge bg-info ms-2 text-nowrap"
                >{{ drv.application_count }} apps</span
              >
            </div>

            <h6 class="text-muted mb-2">{{ drv.company_name }}</h6>

            <p class="small text-muted mb-2" v-if="drv.job_description">
              {{
                drv.job_description.length > 100
                  ? drv.job_description.slice(0, 100) + "..."
                  : drv.job_description
              }}
            </p>

            <div class="row mb-2">
              <div class="col-6" v-if="drv.location">
                <small class="text-muted">Location</small>
                <br />
                <span class="small">{{ drv.location }}</span>
              </div>
              <div class="col-6" v-if="drv.salary_package">
                <small class="text-muted">Package</small>
                <br />
                <span class="small fw-bold">{{ drv.salary_package }}</span>
              </div>
            </div>

            <div class="mb-2">
              <small class="text-muted d-block mb-1">Eligibility</small>
              <span class="badge bg-light text-dark border me-1"
                >Branch: {{ drv.eligibility_branch || "Any" }}</span
              >
              <span class="badge bg-light text-dark border me-1"
                >CGPA: {{ drv.eligibility_cgpa || "Any" }}</span
              >
              <span class="badge bg-light text-dark border"
                >Year: {{ drv.eligibility_year || "Any" }}</span
              >
            </div>

            <div class="mb-3">
              <small class="text-muted">Deadline:</small>
              <span
                class="ms-1 small"
                :class="
                  closingSoon(drv.application_deadline)
                    ? 'text-danger fw-bold'
                    : ''
                "
              >
                {{ renderTimestamp(drv.application_deadline) }}
              </span>
              <span
                v-if="closingSoon(drv.application_deadline)"
                class="badge bg-danger ms-1"
                >Closing soon</span
              >
            </div>

            <div class="mt-auto">
              <div
                v-if="!drv.eligible"
                class="alert alert-danger py-1 px-2 mb-2 small"
              >
                You do not meet the eligibility criteria for this drive.
              </div>

              <button
                v-if="drv.already_applied"
                class="btn btn-secondary w-100"
                disabled
              >
                Already Applied
              </button>
              <button
                v-else-if="!drv.eligible"
                class="btn btn-outline-secondary w-100"
                disabled
              >
                Not Eligible
              </button>
              <button
                v-else
                class="btn btn-primary w-100"
                @click="submitApplication(drv)"
                :disabled="applyingTo === drv.id"
              >
                <span
                  v-if="applyingTo === drv.id"
                  class="spinner-border spinner-border-sm me-1"
                ></span>
                {{ applyingTo === drv.id ? "Applying..." : "Apply Now" }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div
      class="modal fade show d-block"
      tabindex="-1"
      v-if="picked"
      style="background: rgba(0, 0, 0, 0.5)"
      @click.self="picked = null"
    >
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ picked.job_title }}</h5>
            <button
              type="button"
              class="btn-close"
              @click="picked = null"
            ></button>
          </div>
          <div class="modal-body">
            <h6 class="text-muted">{{ picked.company_name }}</h6>
            <hr />
            <div class="row mb-3">
              <div class="col-md-4">
                <strong>Location:</strong>
                <p>{{ picked.location || "-" }}</p>
              </div>
              <div class="col-md-4">
                <strong>Package:</strong>
                <p>{{ picked.salary_package || "-" }}</p>
              </div>
              <div class="col-md-4">
                <strong>Deadline:</strong>
                <p>{{ renderTimestamp(picked.application_deadline) }}</p>
              </div>
            </div>
            <div class="mb-3">
              <strong>Job Description:</strong>
              <p class="mt-1">
                {{ picked.job_description || "No description provided." }}
              </p>
            </div>
            <div class="mb-3">
              <strong>Eligibility:</strong>
              <ul class="mb-0">
                <li>Branch: {{ picked.eligibility_branch || "Any" }}</li>
                <li>
                  Minimum CGPA:
                  {{ picked.eligibility_cgpa || "No minimum" }}
                </li>
                <li>Year: {{ picked.eligibility_year || "Any" }}</li>
              </ul>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="picked = null">
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "../api";

export default {
  name: "StudentDrives",
  data() {
    return {
      allDrives: [],
      keyword: "",
      branchPick: "",
      showEligibleOnly: false,
      busy: false,
      applyingTo: null,
      errText: "",
      notice: "",
      picked: null,
      _debounce: null,
    };
  },
  computed: {
    visibleCards() {
      let pool = this.allDrives;
      if (this.showEligibleOnly) {
        pool = pool.filter((d) => d.eligible && !d.already_applied);
      }
      return pool;
    },
  },
  mounted() {
    this.loadDrives();
  },
  methods: {
    async loadDrives() {
      clearTimeout(this._debounce);
      this._debounce = setTimeout(async () => {
        this.busy = true;
        try {
          const params = {};
          if (this.keyword.trim()) params.search = this.keyword.trim();
          if (this.branchPick) params.branch = this.branchPick;
          const res = await api.get("/student/drives", { params });
          this.allDrives = res.data.data || [];
        } catch (err) {
          this.errText = err.response?.data?.message || "failed to load drives";
        } finally {
          this.busy = false;
        }
      }, 300);
    },
    async submitApplication(drv) {
      if (!confirm(`Apply to "${drv.job_title}" at ${drv.company_name}?`))
        return;

      this.applyingTo = drv.id;
      this.errText = "";
      this.notice = "";
      try {
        const res = await api.post(`/student/drives/${drv.id}/apply`);
        this.notice = res.data.message || "application submitted";
        drv.already_applied = true;
        drv.application_count++;
      } catch (err) {
        this.errText = err.response?.data?.message || "failed to apply";
      } finally {
        this.applyingTo = null;
      }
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
    closingSoon(iso) {
      if (!iso) return false;
      const gap = new Date(iso) - new Date();
      return gap > 0 && gap < 2 * 24 * 60 * 60 * 1000;
    },
  },
};
</script>
