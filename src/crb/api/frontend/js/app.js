
document.addEventListener("DOMContentLoaded", () => {

    // =====================================
    // DOM ELEMENTS
    // =====================================

    const submitButton = document.getElementById("submitResourceBtn");
    const uploadSection = document.getElementById("uploadSection");
    const uploadButton = document.getElementById("uploadBtn");
    const fileInput = document.getElementById("resourceFile");
    const uploadMessage = document.getElementById("uploadMessage");

    const validateButton = document.getElementById("validateResourceBtn");
    const validationSection = document.getElementById("validationSection");
    const runValidationButton = document.getElementById("runValidationBtn");
    const validationResourceId = document.getElementById("validationResourceId");
    const validationResult = document.getElementById("validationResult");

    const agreementButton = document.getElementById("agreementResourceBtn");
    const agreementSection = document.getElementById("agreementSection");
    const runAgreementButton = document.getElementById("runAgreementBtn");
    const agreementFileA = document.getElementById("agreementFileA");
    const agreementFileB = document.getElementById("agreementFileB");
    const agreementResult = document.getElementById("agreementResult");

    const refreshResourcesButton = document.getElementById("refreshResourcesBtn");
    const resourceTableBody = document.getElementById("resourceTableBody");
    const resourceManagementMessage = document.getElementById("resourceManagementMessage");
    const resourceCount = document.getElementById("resourceCount");

    const reportsResourceId = document.getElementById("reportsResourceId");
    const loadReportsButton = document.getElementById("loadReportsBtn");
    const reportsMessage = document.getElementById("reportsMessage");
    const reportsList = document.getElementById("reportsList");
    const createPackageButton = document.getElementById("createPackageBtn");
    const packageResult = document.getElementById("packageResult");

    const totalResourcesElement = document.getElementById("totalResources");
    const validatedResourcesElement = document.getElementById("validatedResources");
    const agreementChecksElement = document.getElementById("agreementChecks");
    const zipPackagesElement = document.getElementById("zipPackages");

    const recentActivityList = document.getElementById("recentActivityList");
    const refreshActivityButton = document.getElementById("refreshActivityBtn");

    const statusContainer = document.querySelector(".system-status");

    // Navigation elements
    const pageTitle = document.getElementById("pageTitle");
    const navigationLinks = document.querySelectorAll(
        ".sidebar nav .nav-link"
    );
    const dashboardSection = document.getElementById("dashboardSection");


    // =====================================
    // HELPER FUNCTIONS
    // =====================================

    function escapeHTML(value) {
        return String(value).replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[character]);
    }


    function showSection(section) {

        if (!section) {
            return;
        }

        // Hide all sections
        document.querySelectorAll(".page-section").forEach(page => {
            page.style.display = "none";
        });

        // Display selected section
        section.style.display = "block";

        // Update active sidebar link
        navigationLinks.forEach(link => {

            link.classList.remove("active");

            if (link.dataset.section === section.id) {
                link.classList.add("active");
            }
        });

        // Update page title
        const selectedLink = document.querySelector(
            `.sidebar nav .nav-link[data-section="${section.id}"]`
        );

        if (pageTitle && selectedLink) {
            pageTitle.textContent = selectedLink.textContent
                .trim()
                .replace(/^[^\w]+/, "");
        }

        // Scroll to top
        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });
    }


    function formatDateTime(timestamp) {

        if (!timestamp) {
            return "Date unavailable";
        }

        const date = new Date(timestamp);

        if (Number.isNaN(date.getTime())) {
            return "Date unavailable";
        }

        return date.toLocaleString();
    }


    // =====================================
    // SIDEBAR NAVIGATION
    // =====================================

    navigationLinks.forEach(link => {

        link.addEventListener("click", event => {

            event.preventDefault();

            const sectionId = link.dataset.section;
            const section = document.getElementById(sectionId);

            if (section) {
                showSection(section);
            }
        });

    });


    // =====================================
    // DASHBOARD QUICK ACTIONS
    // =====================================

    submitButton.addEventListener("click", () => {
        showSection(uploadSection);
    });


    validateButton.addEventListener("click", () => {
        showSection(validationSection);
    });


    agreementButton.addEventListener("click", () => {
        showSection(agreementSection);
    });


    // =====================================
    // DASHBOARD STATISTICS
    // =====================================

    async function loadDashboardStats() {

        try {
            const response = await fetch("/api/dashboard/stats");
            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to load dashboard statistics."
                );
            }

            totalResourcesElement.textContent =
                result.total_resources ?? 0;

            validatedResourcesElement.textContent =
                result.validated_resources ?? 0;

            agreementChecksElement.textContent =
                result.agreement_checks ?? 0;

            zipPackagesElement.textContent =
                result.zip_packages ?? 0;

        } catch (error) {
            console.error("Dashboard statistics error:", error);
        }
    }


    // =====================================
    // RECENT ACTIVITY
    // =====================================

    function getActivityStyle(type) {

        const styles = {
            submission: {
                label: "Submission",
                badge: "bg-primary",
                icon: "↑"
            },
            validation: {
                label: "Validation",
                badge: "bg-success",
                icon: "✓"
            },
            agreement: {
                label: "Agreement",
                badge: "bg-info text-dark",
                icon: "⇄"
            },
            package: {
                label: "ZIP Package",
                badge: "bg-secondary",
                icon: "↓"
            }
        };

        return styles[type] || {
            label: "Activity",
            badge: "bg-dark",
            icon: "•"
        };
    }


    async function loadRecentActivity() {

        refreshActivityButton.disabled = true;
        refreshActivityButton.textContent = "Refreshing...";

        try {
            const response = await fetch("/api/dashboard/activity");
            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to load recent activity."
                );
            }

            const activities = result.activities || [];

            if (activities.length === 0) {

                recentActivityList.innerHTML = `
                    <div class="empty-state">
                        <h5>No recent activity</h5>
                        <p>Your resource operations will appear here.</p>
                    </div>
                `;

                return;
            }

            recentActivityList.innerHTML = activities.map(activity => {

                const style = getActivityStyle(activity.type);

                return `
                    <div class="border rounded p-3 mb-3">

                        <div class="d-flex justify-content-between align-items-start flex-wrap gap-2">

                            <div class="d-flex align-items-center gap-2">

                                <span class="badge ${style.badge}">
                                    ${style.icon} ${style.label}
                                </span>

                                <strong>
                                    ${escapeHTML(activity.title)}
                                </strong>

                            </div>

                            <small class="text-muted">
                                ${escapeHTML(formatDateTime(activity.timestamp))}
                            </small>

                        </div>

                        <p class="mb-2 mt-2">
                            ${escapeHTML(activity.description)}
                        </p>

                        <small class="text-muted">
                            Resource ID:
                            <strong>
                                ${escapeHTML(activity.resource_id || "-")}
                            </strong>
                        </small>

                    </div>
                `;

            }).join("");

        } catch (error) {

            recentActivityList.innerHTML = `
                <div class="alert alert-danger">
                    Unable to load recent activity.
                    ${escapeHTML(error.message)}
                </div>
            `;

            console.error("Recent activity error:", error);

        } finally {

            refreshActivityButton.disabled = false;
            refreshActivityButton.textContent = "Refresh Activity";
        }
    }


    // =====================================
    // BACKEND STATUS
    // =====================================

    async function checkBackendStatus() {

        try {
            const response = await fetch("/health");

            if (!response.ok) {
                throw new Error("Backend unavailable");
            }

            const data = await response.json();

            statusContainer.innerHTML = `
                <span class="status-dot"></span>
                ${escapeHTML(data.application)} Online
            `;

        } catch (error) {

            statusContainer.textContent = "Backend Offline";
            console.error(error);
        }
    }


    checkBackendStatus();


    // =====================================
    // SUBMIT RESOURCE
    // =====================================

    uploadButton.addEventListener("click", async () => {

        const file = fileInput.files[0];

        if (!file) {

            uploadMessage.innerHTML = `
                <div class="alert alert-warning">
                    Please select a TSV file first.
                </div>
            `;

            return;
        }

        if (!file.name.toLowerCase().endsWith(".tsv")) {

            uploadMessage.innerHTML = `
                <div class="alert alert-danger">
                    Only TSV files are allowed.
                </div>
            `;

            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        uploadButton.disabled = true;
        uploadButton.textContent = "Uploading...";

        try {
            const response = await fetch("/api/resources/submit", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Upload failed.");
            }

            uploadMessage.innerHTML = `
                <div class="alert alert-success">
                    <strong>${escapeHTML(result.message)}</strong><br>
                    Filename: ${escapeHTML(result.filename)}<br>
                    Resource ID: ${escapeHTML(result.resource_id)}
                </div>
            `;

            validationResourceId.value = result.resource_id;

            await loadResources();

        } catch (error) {

            uploadMessage.innerHTML = `
                <div class="alert alert-danger">
                    ${escapeHTML(error.message)}
                </div>
            `;

        } finally {

            uploadButton.disabled = false;
            uploadButton.textContent = "Upload Resource";
        }
    });


    // =====================================
    // SCHEMA VALIDATION
    // =====================================

    runValidationButton.addEventListener("click", async () => {

        const resourceId = validationResourceId.value.trim();

        if (!resourceId) {

            validationResult.innerHTML = `
                <div class="alert alert-warning">
                    Please enter a Resource ID.
                </div>
            `;

            return;
        }

        runValidationButton.disabled = true;
        runValidationButton.textContent = "Validating...";

        validationResult.innerHTML = `
            <div class="alert alert-info">
                Schema validation is in progress...
            </div>
        `;

        try {
            const response = await fetch(
                `/api/resources/${encodeURIComponent(resourceId)}/validate`,
                { method: "POST" }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Validation failed.");
            }

            const statusClass = result.valid
                ? "alert-success"
                : "alert-danger";

            let issuesHTML = "";

            if (result.issues && result.issues.length > 0) {

                issuesHTML = `
                    <h5 class="mt-4">Validation Issues</h5>

                    <div class="table-responsive">
                        <table class="table table-bordered table-striped">

                            <thead>
                                <tr>
                                    <th>Row</th>
                                    <th>Column</th>
                                    <th>Type</th>
                                    <th>Message</th>
                                </tr>
                            </thead>

                            <tbody>
                                ${result.issues.map(issue => `
                                    <tr>
                                        <td>${escapeHTML(issue.row ?? "-")}</td>
                                        <td>${escapeHTML(issue.column ?? "-")}</td>
                                        <td>${escapeHTML(issue.type ?? "-")}</td>
                                        <td>${escapeHTML(issue.message ?? "-")}</td>
                                    </tr>
                                `).join("")}
                            </tbody>

                        </table>
                    </div>
                `;

            } else {

                issuesHTML = `
                    <p class="mt-3">No validation issues found.</p>
                `;
            }

            validationResult.innerHTML = `
                <div class="alert ${statusClass}">

                    <h5>
                        ${result.valid ? "Resource Valid" : "Resource Invalid"}
                    </h5>

                    <p>${escapeHTML(result.message)}</p>

                    <strong>Resource ID:</strong>
                    ${escapeHTML(result.resource_id)}<br>

                    <strong>Total Issues:</strong>
                    ${result.total_issues}

                </div>

                ${issuesHTML}
            `;

            await loadResources();

        } catch (error) {

            validationResult.innerHTML = `
                <div class="alert alert-danger">
                    ${escapeHTML(error.message)}
                </div>
            `;

        } finally {

            runValidationButton.disabled = false;
            runValidationButton.textContent = "Run Validation";
        }
    });


    // =====================================
    // AGREEMENT ANALYSIS
    // =====================================

    runAgreementButton.addEventListener("click", async () => {

        const fileA = agreementFileA.files[0];
        const fileB = agreementFileB.files[0];

        if (!fileA || !fileB) {

            agreementResult.innerHTML = `
                <div class="alert alert-warning">
                    Please select both annotator TSV files.
                </div>
            `;

            return;
        }

        if (
            !fileA.name.toLowerCase().endsWith(".tsv") ||
            !fileB.name.toLowerCase().endsWith(".tsv")
        ) {

            agreementResult.innerHTML = `
                <div class="alert alert-danger">
                    Both files must be TSV files.
                </div>
            `;

            return;
        }

        const formData = new FormData();
        formData.append("file_a", fileA);
        formData.append("file_b", fileB);

        runAgreementButton.disabled = true;
        runAgreementButton.textContent = "Comparing...";

        agreementResult.innerHTML = `
            <div class="alert alert-info">
                Agreement analysis is in progress...
            </div>
        `;

        try {
            const response = await fetch("/api/resources/agreement", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Agreement analysis failed."
                );
            }

            agreementResult.innerHTML = `
                <div class="alert alert-success">

                    <h5>Agreement Analysis Completed</h5>

                    <h2 class="my-3">
                        ${escapeHTML(result.agreement_percentage)}%
                    </h2>

                    <strong>Annotator A:</strong>
                    ${escapeHTML(result.file_a)}<br>

                    <strong>Annotator B:</strong>
                    ${escapeHTML(result.file_b)}<br>

                    <strong>Resource ID:</strong>
                    ${escapeHTML(result.resource_id)}<br>

                    <p class="mt-3 mb-0">
                        ${escapeHTML(result.message)}
                    </p>

                </div>
            `;

            await loadResources();

        } catch (error) {

            agreementResult.innerHTML = `
                <div class="alert alert-danger">
                    ${escapeHTML(error.message)}
                </div>
            `;

        } finally {

            runAgreementButton.disabled = false;
            runAgreementButton.textContent = "Compare Annotations";
        }
    });


    // =====================================
    // REPORTS & DOWNLOADS
    // =====================================

    function populateReportsResourceOptions(resources) {

        const selectedValue = reportsResourceId.value;

        reportsResourceId.innerHTML = `
            <option value="">Select a resource...</option>
        `;

        (resources || []).forEach(resource => {

            const option = document.createElement("option");

            option.value = resource.resource_id;

            option.textContent =
                `${resource.filename} (${resource.resource_id})`;

            reportsResourceId.appendChild(option);
        });

        if (
            selectedValue &&
            [...reportsResourceId.options].some(
                option => option.value === selectedValue
            )
        ) {
            reportsResourceId.value = selectedValue;
        }
    }


    // LOAD REPORTS

    async function loadReports() {

        const resourceId = reportsResourceId.value.trim();

        if (!resourceId) {

            reportsMessage.innerHTML = `
                <div class="alert alert-warning">
                    Please select a Resource ID.
                </div>
            `;

            reportsList.innerHTML = "";
            createPackageButton.disabled = true;
            packageResult.innerHTML = "";

            return;
        }

        loadReportsButton.disabled = true;
        loadReportsButton.textContent = "Loading...";

        reportsMessage.innerHTML = `
            <div class="alert alert-info">
                Loading available reports...
            </div>
        `;

        reportsList.innerHTML = "";
        packageResult.innerHTML = "";

        try {
            const response = await fetch(
                `/api/resources/${encodeURIComponent(resourceId)}/reports`
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to load reports."
                );
            }

            const canCreatePackage = (result.reports || [])
                .some(report => report.name === "report.json");

            createPackageButton.disabled = !canCreatePackage;

            if (!result.reports || result.reports.length === 0) {

                reportsList.innerHTML = `
                    <div class="alert alert-secondary">
                        No reports are available for this resource yet.
                        Run validation or agreement analysis first.
                    </div>
                `;

            } else {

                const reportRows = result.reports.map(report => `
                    <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 border rounded p-3 mb-2">

                        <div>
                            <strong>${escapeHTML(report.name)}</strong>

                            <div class="text-muted small">
                                Available report
                            </div>
                        </div>

                        <a class="btn btn-outline-primary btn-sm"
                           href="${escapeHTML(report.download_url)}"
                           download>
                            Download Report
                        </a>

                    </div>
                `).join("");

                const packageNote = canCreatePackage
                    ? ""
                    : `
                        <div class="alert alert-warning mt-3 mb-0">
                            ZIP packaging is not available because
                            the required validation report.json is missing.
                        </div>
                    `;

                reportsList.innerHTML = `
                    <h5>Available Reports (${result.total_reports})</h5>
                    ${reportRows}
                    ${packageNote}
                `;
            }

            reportsMessage.innerHTML = `
                <div class="alert alert-success">
                    Resource reports loaded successfully.
                </div>
            `;

        } catch (error) {

            reportsMessage.innerHTML = `
                <div class="alert alert-danger">
                    ${escapeHTML(error.message)}
                </div>
            `;

            reportsList.innerHTML = "";
            createPackageButton.disabled = true;

        } finally {

            loadReportsButton.disabled = false;
            loadReportsButton.textContent = "Load Reports";
        }
    }


    // CREATE ZIP PACKAGE

    async function createPackage() {

        const resourceId = reportsResourceId.value.trim();

        if (!resourceId) {

            packageResult.innerHTML = `
                <div class="alert alert-warning">
                    Please select a resource ID first.
                </div>
            `;

            return;
        }

        createPackageButton.disabled = true;
        createPackageButton.textContent = "Creating ZIP...";

        packageResult.innerHTML = `
            <div class="alert alert-info">
                Creating ZIP package...
            </div>
        `;

        try {
            const response = await fetch(
                `/api/resources/${encodeURIComponent(resourceId)}/package`,
                { method: "POST" }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to create ZIP package."
                );
            }

            packageResult.innerHTML = `
                <div class="alert alert-success">

                    <strong>${escapeHTML(result.message)}</strong><br>

                    File: ${escapeHTML(result.filename)}<br>

                    <a class="btn btn-success btn-sm mt-2"
                       href="${escapeHTML(result.download_url)}"
                       download>
                        Download ZIP Package
                    </a>

                </div>
            `;

            await loadDashboardStats();
            await loadRecentActivity();

        } catch (error) {

            packageResult.innerHTML = `
                <div class="alert alert-danger">
                    ${escapeHTML(error.message)}
                </div>
            `;

        } finally {

            createPackageButton.disabled = false;
            createPackageButton.textContent = "Create ZIP Package";
        }
    }


    // REPORT BUTTON EVENTS

    loadReportsButton.addEventListener("click", loadReports);

    createPackageButton.addEventListener("click", createPackage);

    reportsResourceId.addEventListener("change", () => {

        reportsMessage.innerHTML = "";

        reportsList.innerHTML = `
            <p class="text-muted">
                Click Load Reports to view available reports.
            </p>
        `;

        packageResult.innerHTML = "";

        createPackageButton.disabled = true;
    });


    // =====================================
    // RESOURCE MANAGEMENT
    // =====================================

    async function loadResources() {

        refreshResourcesButton.disabled = true;
        refreshResourcesButton.textContent = "Loading...";

        resourceManagementMessage.innerHTML = `
            <div class="alert alert-info">
                Loading stored resources...
            </div>
        `;

        try {
            const response = await fetch("/api/resources");

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to load resources."
                );
            }

            // Populate Reports dropdown
            populateReportsResourceOptions(result.resources);

            resourceTableBody.innerHTML = "";

            if (!result.resources || result.resources.length === 0) {

                resourceTableBody.innerHTML = `
                    <tr>
                        <td colspan="6" class="text-center">
                            No resources found.
                        </td>
                    </tr>
                `;

            } else {

                result.resources.forEach(resource => {

                    const row = document.createElement("tr");

                    const sizeKB = (
                        Number(resource.size || 0) / 1024
                    ).toFixed(2);

                    const createdDate = resource.date !== "Unknown"
                        ? new Date(resource.date).toLocaleString()
                        : "Unknown";

                    row.innerHTML = `
                        <td>${escapeHTML(resource.resource_id)}</td>
                        <td>${escapeHTML(resource.filename)}</td>
                        <td>${sizeKB}</td>
                        <td>${escapeHTML(createdDate)}</td>

                        <td>
                            ${resource.has_validation_report
                                ? '<span class="badge bg-success">Available</span>'
                                : '<span class="badge bg-secondary">Not available</span>'}
                        </td>

                        <td>
                            ${resource.has_agreement_report
                                ? '<span class="badge bg-success">Available</span>'
                                : '<span class="badge bg-secondary">Not available</span>'}
                        </td>
                    `;

                    resourceTableBody.appendChild(row);
                });
            }

            resourceCount.textContent =
                `Total Resources: ${result.total_resources}`;

            resourceManagementMessage.innerHTML = `
                <div class="alert alert-success">
                    Resources loaded successfully.
                </div>
            `;

            // Refresh statistics and activity
            await loadDashboardStats();
            await loadRecentActivity();

        } catch (error) {

            resourceManagementMessage.innerHTML = `
                <div class="alert alert-danger">
                    ${escapeHTML(error.message)}
                </div>
            `;

            resourceTableBody.innerHTML = `
                <tr>
                    <td colspan="6" class="text-center">
                        Unable to load resources.
                    </td>
                </tr>
            `;

        } finally {

            refreshResourcesButton.disabled = false;
            refreshResourcesButton.textContent = "Refresh Resources";
        }
    }


    // =====================================
    // REFRESH BUTTON EVENTS
    // =====================================

    refreshResourcesButton.addEventListener("click", loadResources);

    refreshActivityButton.addEventListener("click", loadRecentActivity);


    // =====================================
    // INITIAL LOAD
    // =====================================

    // Show Dashboard only when website opens
    showSection(dashboardSection);

    // Load dashboard data
    loadDashboardStats();
    loadRecentActivity();
    loadResources();

});
