<template>
  <div
    class="d-flex align-items-center justify-content-center py-3"
    style="min-height: calc(100vh - 56px)"
  >
    <div class="w-100" style="max-width: 520px">
      <div class="text-center mb-3">
        <h4 class="fw-bold mb-1">Create Account</h4>
        <p class="text-muted small mb-0">Join Campus Placements</p>
      </div>

      <div class="card border-0 shadow">
        <div class="card-body p-4">
          <div
            v-if="errText"
            class="alert alert-danger py-2 small alert-dismissible fade show"
          >
            {{ errText }}
            <button
              type="button"
              class="btn-close btn-close-sm"
              @click="errText = ''"
            ></button>
          </div>

          <div v-if="successText" class="alert alert-success py-2 small">
            {{ successText }}
          </div>

          <form @submit.prevent="handleSubmit">
            <div class="mb-3">
              <label class="form-label small fw-semibold">Register as</label>
              <div class="btn-group w-100">
                <button
                  type="button"
                  class="btn btn-sm"
                  :class="
                    accountType === 'student'
                      ? 'btn-primary'
                      : 'btn-outline-primary'
                  "
                  @click="accountType = 'student'"
                >
                  Student
                </button>
                <button
                  type="button"
                  class="btn btn-sm"
                  :class="
                    accountType === 'company'
                      ? 'btn-primary'
                      : 'btn-outline-primary'
                  "
                  @click="accountType = 'company'"
                >
                  Company
                </button>
              </div>
            </div>

            <div class="row">
              <div class="col-7 mb-2">
                <label for="regEmail" class="form-label small fw-semibold"
                  >Email</label
                >
                <input
                  type="email"
                  class="form-control form-control-sm"
                  id="regEmail"
                  v-model="emailInput"
                  required
                  placeholder="you@example.com"
                />
              </div>
              <div class="col-5 mb-2">
                <label for="regPass" class="form-label small fw-semibold"
                  >Password</label
                >
                <input
                  type="password"
                  class="form-control form-control-sm"
                  id="regPass"
                  v-model="passInput"
                  required
                  minlength="4"
                  placeholder="Min 4 chars"
                />
              </div>
            </div>

            <template v-if="accountType === 'student'">
              <div class="row">
                <div class="col-6 mb-2">
                  <label for="stuName" class="form-label small fw-semibold"
                    >Full Name</label
                  >
                  <input
                    type="text"
                    class="form-control form-control-sm"
                    id="stuName"
                    v-model="fullName"
                    required
                    placeholder="Your name"
                  />
                </div>
                <div class="col-6 mb-2">
                  <label for="stuPhone" class="form-label small fw-semibold"
                    >Phone</label
                  >
                  <input
                    type="tel"
                    class="form-control form-control-sm"
                    id="stuPhone"
                    v-model="mobile"
                    placeholder="Optional"
                  />
                </div>
              </div>

              <div class="row">
                <div class="col-4 mb-2">
                  <label for="stuBranch" class="form-label small fw-semibold"
                    >Branch</label
                  >
                  <select
                    class="form-select form-select-sm"
                    id="stuBranch"
                    v-model="dept"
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
                <div class="col-4 mb-2">
                  <label for="stuGpa" class="form-label small fw-semibold"
                    >CGPA</label
                  >
                  <input
                    type="number"
                    class="form-control form-control-sm"
                    id="stuGpa"
                    v-model.number="gpa"
                    step="0.01"
                    min="0"
                    max="10"
                    required
                    placeholder="0.00"
                  />
                </div>
                <div class="col-4 mb-2">
                  <label for="stuYear" class="form-label small fw-semibold"
                    >Year</label
                  >
                  <select
                    class="form-select form-select-sm"
                    id="stuYear"
                    v-model.number="studyYear"
                    required
                  >
                    <option value="" disabled>Select</option>
                    <option :value="1">1st</option>
                    <option :value="2">2nd</option>
                    <option :value="3">3rd</option>
                    <option :value="4">4th</option>
                  </select>
                </div>
              </div>
            </template>

            <template v-if="accountType === 'company'">
              <div class="row">
                <div class="col-6 mb-2">
                  <label for="orgName" class="form-label small fw-semibold"
                    >Company Name</label
                  >
                  <input
                    type="text"
                    class="form-control form-control-sm"
                    id="orgName"
                    v-model="orgName"
                    required
                    placeholder="Company name"
                  />
                </div>
                <div class="col-6 mb-2">
                  <label for="orgSector" class="form-label small fw-semibold"
                    >Industry</label
                  >
                  <input
                    type="text"
                    class="form-control form-control-sm"
                    id="orgSector"
                    v-model="sector"
                    placeholder="e.g. IT, Finance"
                  />
                </div>
              </div>

              <div class="row">
                <div class="col-6 mb-2">
                  <label for="orgHr" class="form-label small fw-semibold"
                    >HR Contact</label
                  >
                  <input
                    type="text"
                    class="form-control form-control-sm"
                    id="orgHr"
                    v-model="hrInfo"
                    placeholder="HR email or phone"
                  />
                </div>
                <div class="col-6 mb-2">
                  <label for="orgSite" class="form-label small fw-semibold"
                    >Website</label
                  >
                  <input
                    type="url"
                    class="form-control form-control-sm"
                    id="orgSite"
                    v-model="siteUrl"
                    placeholder="https://..."
                  />
                </div>
              </div>

              <div class="mb-2">
                <label for="orgAbout" class="form-label small fw-semibold"
                  >Description</label
                >
                <textarea
                  class="form-control form-control-sm"
                  id="orgAbout"
                  v-model="aboutText"
                  rows="2"
                  placeholder="Brief company description"
                ></textarea>
              </div>
            </template>

            <button
              type="submit"
              class="btn btn-primary w-100 py-2 mt-2"
              :disabled="busy"
            >
              <span
                v-if="busy"
                class="spinner-border spinner-border-sm me-1"
              ></span>
              {{ busy ? "Creating account..." : "Create Account" }}
            </button>
          </form>

          <div class="text-center mt-3">
            <small class="text-muted">
              Already have an account?
              <router-link to="/login" class="text-decoration-none"
                >Sign in</router-link
              >
            </small>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "../api";
import auth from "../store";

export default {
  name: "RegisterPage",
  data() {
    return {
      accountType: "student",
      emailInput: "",
      passInput: "",
      fullName: "",
      dept: "",
      gpa: "",
      studyYear: "",
      mobile: "",
      orgName: "",
      hrInfo: "",
      siteUrl: "",
      sector: "",
      aboutText: "",
      errText: "",
      successText: "",
      busy: false,
    };
  },
  methods: {
    async handleSubmit() {
      this.errText = "";
      this.successText = "";
      this.busy = true;

      let body = {
        email: this.emailInput,
        password: this.passInput,
        role: this.accountType,
      };

      if (this.accountType === "student") {
        body.name = this.fullName;
        body.branch = this.dept;
        body.cgpa = this.gpa;
        body.year = this.studyYear;
        body.phone = this.mobile;
      } else {
        body.company_name = this.orgName;
        body.hr_contact = this.hrInfo;
        body.website = this.siteUrl;
        body.industry = this.sector;
        body.description = this.aboutText;
      }

      try {
        const res = await api.post("/auth/register", body);
        const { token, user } = res.data.data;
        auth.login(token, user.role, user.email);

        if (user.role === "company") this.$router.push("/company/dashboard");
        else if (user.role === "student")
          this.$router.push("/student/dashboard");
      } catch (err) {
        this.errText = err.response?.data?.message || "registration failed";
      } finally {
        this.busy = false;
      }
    },
  },
};
</script>
