
document.addEventListener("DOMContentLoaded", () => {
    const API_URL = "/api/applications/";

    let currentPage = 1;
    let totalCount = 0;
    let nextPageUrl = null;
    let previousPageUrl = null;
    let searchTimeout = null;

    const elements = {
        formCard: document.getElementById("applicationFormCard"),
        form: document.getElementById("applicationForm"),
        formHeading: document.getElementById("formHeading"),
        applicationId: document.getElementById("applicationId"),
        saveButton: document.getElementById("saveApplicationButton"),

        feedback: document.getElementById("feedbackMessage"),

        loading: document.getElementById("applicationsLoading"),
        error: document.getElementById("applicationsError"),
        tableWrapper: document.getElementById("applicationsTableWrapper"),
        tableBody: document.getElementById("applicationsTableBody"),
        empty: document.getElementById("emptyApplications"),

        search: document.getElementById("searchApplications"),
        status: document.getElementById("filterStatus"),
        ordering: document.getElementById("sortApplications"),

        previous: document.getElementById("previousPage"),
        next: document.getElementById("nextPage"),

        resultsCount: document.getElementById("resultsCount"),
        paginationInfo: document.getElementById("paginationInfo"),

        total: document.getElementById("totalApplications"),
        interviews: document.getElementById("interviewApplications"),
        offers: document.getElementById("offerApplications"),
        rejected: document.getElementById("rejectedApplications")
    };

    function getCookie(name) {
        const cookies = document.cookie
            .split(";")
            .map(cookie => cookie.trim());

        for (const cookie of cookies) {
            if (cookie.startsWith(`${name}=`)) {
                return decodeURIComponent(cookie.substring(name.length + 1));
            }
        }

        return null;
    }

    async function apiRequest(url, options = {}) {
        const headers = {
            "Accept": "application/json",
            ...options.headers
        };

        if (options.body) {
            headers["Content-Type"] = "application/json";
        }

        if (["POST", "PUT", "PATCH", "DELETE"].includes(options.method)) {
            const csrfToken = getCookie("csrftoken");

            if (csrfToken) {
                headers["X-CSRFToken"] = csrfToken;
            }
        }

        const response = await fetch(url, {
            ...options,
            headers,
            credentials: "same-origin"
        });

        if (response.status === 204) {
            if (!response.ok) {
                throw new Error("The request could not be completed.");
            }

            return null;
        }

        const contentType = response.headers.get("content-type") || "";

        let data = null;

        if (contentType.includes("application/json")) {
            data = await response.json();
        } else {
            const responseText = await response.text();

            if (!response.ok) {
                throw new Error(
                    `Request failed (${response.status}). Please log in again if your session has expired.`
                );
            }

            return responseText;
        }

        if (!response.ok) {
            throw new Error(formatApiError(data));
        }

        return data;
    }

    function formatApiError(data) {
        if (!data) {
            return "Something went wrong. Please try again.";
        }

        if (typeof data.detail === "string") {
            return data.detail;
        }

        const messages = [];

        Object.entries(data).forEach(([field, errors]) => {
            const readableField = field.replaceAll("_", " ");

            if (Array.isArray(errors)) {
                messages.push(`${readableField}: ${errors.join(" ")}`);
            } else if (typeof errors === "string") {
                messages.push(`${readableField}: ${errors}`);
            }
        });

        return messages.length
            ? messages.join(" | ")
            : "The request could not be completed. Please check your input.";
    }

    function showFeedback(message, type = "success") {
        elements.feedback.textContent = message;
        elements.feedback.className = `alert alert-${type}`;
        elements.feedback.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });
    }

    function hideFeedback() {
        elements.feedback.classList.add("d-none");
    }

    function setLoading(isLoading) {
        elements.loading.classList.toggle("d-none", !isLoading);

        if (isLoading) {
            elements.tableWrapper.classList.add("d-none");
            elements.empty.classList.add("d-none");
            elements.error.classList.add("d-none");
        }
    }

    function setError(message) {
        elements.error.textContent = message;
        elements.error.classList.remove("d-none");
        elements.tableWrapper.classList.add("d-none");
        elements.empty.classList.add("d-none");
    }

    function formatDate(dateValue) {
        if (!dateValue) {
            return "—";
        }

        const date = new Date(`${dateValue}T00:00:00`);

        if (Number.isNaN(date.getTime())) {
            return dateValue;
        }

        return date.toLocaleDateString("en-IN", {
            day: "2-digit",
            month: "short",
            year: "numeric"
        });
    }

    function humanize(value) {
        if (!value) {
            return "Not specified";
        }

        return String(value)
            .toLowerCase()
            .replaceAll("_", " ")
            .replace(/\b\w/g, character => character.toUpperCase());
    }

    function statusClass(status) {
        const classes = {
            SAVED: "bg-secondary",
            APPLIED: "bg-primary",
            ASSESSMENT: "bg-info text-dark",
            INTERVIEW: "bg-warning text-dark",
            OFFER: "bg-success",
            REJECTED: "bg-danger",
            WITHDRAWN: "bg-dark"
        };

        return classes[status] || "bg-secondary";
    }

    function createCell(text, className = "") {
        const cell = document.createElement("td");
        cell.textContent = text || "—";

        if (className) {
            cell.className = className;
        }

        return cell;
    }

    function createActionButton(label, className, handler) {
        const button = document.createElement("button");

        button.type = "button";
        button.textContent = label;
        button.className = className;
        button.addEventListener("click", handler);

        return button;
    }

    function renderApplications(applications) {
        elements.tableBody.replaceChildren();

        applications.forEach(application => {
            const row = document.createElement("tr");

            const companyCell = createCell(application.company_name, "ps-3 fw-semibold");
            const jobCell = createCell(application.job_title);
            const locationCell = createCell(application.location);

            const statusCell = document.createElement("td");
            const statusBadge = document.createElement("span");

            statusBadge.className = `badge ${statusClass(application.status)}`;
            statusBadge.textContent = humanize(application.status);
            statusCell.appendChild(statusBadge);

            const dateCell = createCell(formatDate(application.applied_date));

            const actionsCell = document.createElement("td");
            actionsCell.className = "text-end pe-3";

            const actionsContainer = document.createElement("div");
            actionsContainer.className = "d-flex justify-content-end gap-2";

            const editButton = createActionButton(
                "Edit",
                "btn btn-sm btn-outline-primary",
                () => editApplication(application)
            );

            const deleteButton = createActionButton(
                "Delete",
                "btn btn-sm btn-outline-danger",
                () => deleteApplication(application)
            );

            actionsContainer.append(editButton, deleteButton);
            actionsCell.appendChild(actionsContainer);

            row.append(
                companyCell,
                jobCell,
                locationCell,
                statusCell,
                dateCell,
                actionsCell
            );

            elements.tableBody.appendChild(row);
        });

        elements.tableWrapper.classList.remove("d-none");
        elements.empty.classList.add("d-none");
    }

    function updatePagination(data) {
        totalCount = data.count || 0;
        nextPageUrl = data.next;
        previousPageUrl = data.previous;

        const pageSize = 10;
        const totalPages = Math.max(1, Math.ceil(totalCount / pageSize));

        const current = new URLSearchParams(
            window.location.search
        ).get("page");

        currentPage = current ? Number(current) : currentPage;

        elements.resultsCount.textContent =
            `${totalCount} application${totalCount === 1 ? "" : "s"}`;

        elements.paginationInfo.textContent =
            `Page ${currentPage} of ${totalPages}`;

        elements.previous.disabled = !previousPageUrl;
        elements.next.disabled = !nextPageUrl;
    }

    async function loadApplications(url = null) {
        hideFeedback();
        setLoading(true);

        try {
            let requestUrl = url;

            if (!requestUrl) {
                const params = new URLSearchParams();

                params.set("page", currentPage);
                params.set("ordering", elements.ordering.value);

                if (elements.search.value.trim()) {
                    params.set("search", elements.search.value.trim());
                }

                if (elements.status.value) {
                    params.set("status", elements.status.value);
                }

                requestUrl = `${API_URL}?${params.toString()}`;
            }

            const data = await apiRequest(requestUrl);

            const applications = Array.isArray(data)
                ? data
                : (data.results || []);

            renderApplications(applications);

            if (Array.isArray(data)) {
                updatePagination({
                    count: data.length,
                    next: null,
                    previous: null
                });
            } else {
                updatePagination(data);
            }

            setLoading(false);

            if (applications.length === 0) {
                elements.tableWrapper.classList.add("d-none");
                elements.empty.classList.remove("d-none");
            }

            await loadStatistics();

        } catch (error) {
            setLoading(false);
            setError(error.message);
        }
    }

    async function loadStatistics() {
        try {
            const data = await apiRequest("/api/dashboard/");

            const applications = data.applications || {};

            elements.total.textContent =
                applications.total ?? 0;

            elements.interviews.textContent =
                applications.by_status?.INTERVIEW ?? 0;

            elements.offers.textContent =
                applications.offers ?? 0;

            elements.rejected.textContent =
                applications.rejections ?? 0;

        } catch (error) {
            console.error("Could not load application statistics:", error);
        }
    }

    function openForm() {
        elements.formCard.classList.remove("d-none");
        elements.formCard.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }

    function closeForm() {
        elements.formCard.classList.add("d-none");
        resetForm();
    }

    function resetForm() {
        elements.form.reset();
        elements.applicationId.value = "";
        elements.formHeading.textContent = "Add New Application";
        elements.saveButton.textContent = "Save Application";
        document.getElementById("salaryCurrency").value = "INR";
    }

    function setValue(id, value) {
        document.getElementById(id).value = value ?? "";
    }

    function editApplication(application) {
        elements.applicationId.value = application.id;

        setValue("companyName", application.company_name);
        setValue("jobTitle", application.job_title);
        setValue("jobUrl", application.job_url);
        setValue("location", application.location);
        setValue("employmentType", application.employment_type);
        setValue("workMode", application.work_mode);
        setValue("applicationStatus", application.status);
        setValue("appliedDate", application.applied_date);
        setValue("salaryMin", application.salary_min);
        setValue("salaryMax", application.salary_max);
        setValue("salaryCurrency", application.salary_currency || "INR");
        setValue("jobDescription", application.job_description);
        setValue("applicationNotes", application.notes);

        elements.formHeading.textContent = "Edit Application";
        elements.saveButton.textContent = "Update Application";

        openForm();
    }

    function getFormData() {
        const numberOrNull = value => {
            if (value === "") {
                return null;
            }

            const number = Number(value);
            return Number.isFinite(number) ? number : null;
        };

        return {
            company_name: document.getElementById("companyName").value.trim(),
            job_title: document.getElementById("jobTitle").value.trim(),
            job_url: document.getElementById("jobUrl").value.trim() || null,
            location: document.getElementById("location").value.trim() || null,
            employment_type: document.getElementById("employmentType").value || null,
            work_mode: document.getElementById("workMode").value || null,
            status: document.getElementById("applicationStatus").value,
            applied_date: document.getElementById("appliedDate").value || null,
            salary_min: numberOrNull(document.getElementById("salaryMin").value),
            salary_max: numberOrNull(document.getElementById("salaryMax").value),
            salary_currency: document.getElementById("salaryCurrency").value.trim() || "INR",
            job_description: document.getElementById("jobDescription").value.trim(),
            notes: document.getElementById("applicationNotes").value.trim()
        };
    }

    async function saveApplication(event) {
        event.preventDefault();
        hideFeedback();

        const applicationId = elements.applicationId.value;
        const isEditing = Boolean(applicationId);

        const url = isEditing
            ? `${API_URL}${applicationId}/`
            : API_URL;

        const method = isEditing ? "PATCH" : "POST";

        elements.saveButton.disabled = true;
        elements.saveButton.textContent = isEditing ? "Updating..." : "Saving...";

        try {
            await apiRequest(url, {
                method,
                body: JSON.stringify(getFormData())
            });

            closeForm();

            currentPage = 1;
            window.history.replaceState({}, "", window.location.pathname);

            await loadApplications();

            showFeedback(
                isEditing
                    ? "Application updated successfully."
                    : "Application added successfully.",
                "success"
            );

        } catch (error) {
            showFeedback(error.message, "danger");

        } finally {
            elements.saveButton.disabled = false;

            elements.saveButton.textContent = isEditing
                ? "Update Application"
                : "Save Application";
        }
    }

    async function deleteApplication(application) {
        const confirmed = window.confirm(
            `Are you sure you want to delete your application at ${application.company_name}?`
        );

        if (!confirmed) {
            return;
        }

        try {
            await apiRequest(`${API_URL}${application.id}/`, {
                method: "DELETE"
            });

            showFeedback("Application deleted successfully.", "success");

            await loadApplications();

        } catch (error) {
            showFeedback(error.message, "danger");
        }
    }

    function resetFilters() {
        elements.search.value = "";
        elements.status.value = "";
        elements.ordering.value = "-created_at";

        currentPage = 1;
        window.history.replaceState({}, "", window.location.pathname);

        loadApplications();
    }

    function goToPage(url) {
        if (!url) {
            return;
        }

        const parsedUrl = new URL(url, window.location.origin);
        const page = Number(parsedUrl.searchParams.get("page") || 1);

        currentPage = page;

        window.history.replaceState(
            {},
            "",
            `${window.location.pathname}?page=${currentPage}`
        );

        loadApplications(url);
    }

    // Event listeners

    document.getElementById("toggleApplicationForm")
        .addEventListener("click", () => {
            resetForm();
            openForm();
        });

    document.getElementById("emptyStateAddButton")
        .addEventListener("click", () => {
            resetForm();
            openForm();
        });

    document.getElementById("closeApplicationForm")
        .addEventListener("click", closeForm);

    document.getElementById("cancelApplicationButton")
        .addEventListener("click", closeForm);

    elements.form.addEventListener("submit", saveApplication);

    elements.status.addEventListener("change", () => {
        currentPage = 1;
        loadApplications();
    });

    elements.ordering.addEventListener("change", () => {
        currentPage = 1;
        loadApplications();
    });

    elements.search.addEventListener("input", () => {
        window.clearTimeout(searchTimeout);

        searchTimeout = window.setTimeout(() => {
            currentPage = 1;
            loadApplications();
        }, 400);
    });

    document.getElementById("resetFilters")
        .addEventListener("click", resetFilters);

    elements.previous.addEventListener("click", () => {
        goToPage(previousPageUrl);
    });

    elements.next.addEventListener("click", () => {
        goToPage(nextPageUrl);
    });

    // Load applications when the page opens.
    const initialPage = Number(
        new URLSearchParams(window.location.search).get("page") || 1
    );

    currentPage = Number.isInteger(initialPage) && initialPage > 0
        ? initialPage
        : 1;

    loadApplications();
});
