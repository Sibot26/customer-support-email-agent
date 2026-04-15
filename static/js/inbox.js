/**
 * Inbox - Email List and Details View
 */

const API_BASE = "/api/v1";

// DOM Elements
const emailList = document.getElementById("emailList");
const emailCount = document.getElementById("emailCount");
const emptyInbox = document.getElementById("emptyInbox");

const detailContainer = document.getElementById("detailContainer");
const detailEmpty = document.getElementById("detailEmpty");
const processingStatus = document.getElementById("processingStatus");
const agentOutput = document.getElementById("agentOutput");
const errorDetail = document.getElementById("errorDetail");
const errorDetailText = document.getElementById("errorDetailText");

let currentEmail = null;

// ── Inbox loading ────────────────────────────────────────────────────────────

async function loadInbox() {
    try {
        const response = await apiFetch(`${API_BASE}/inbox`);
        const data = await response.json();
        const emails = data.emails || [];

        emailCount.textContent = emails.length;

        if (emails.length === 0) {
            emptyInbox.classList.remove("hidden");
            emailList.innerHTML = "";
        } else {
            emptyInbox.classList.add("hidden");
            renderEmailList(emails);
        }

        // Keep selected email highlighted after refresh
        if (currentEmail) {
            const item = document.querySelector(`[data-message-id="${currentEmail.message_id}"]`);
            if (item) item.classList.add("active");
        }
    } catch (error) {
        console.error("Failed to load inbox:", error);
    }
}

async function loadPendingCount() {
    try {
        const badge = document.getElementById("pendingBadge");
        if (!badge) return;
        const res = await apiFetch(`${API_BASE}/review/pending`);
        const data = await res.json();
        const count = data.total || 0;
        badge.textContent = count;
        badge.classList.toggle("hidden", count === 0);
    } catch (_) {}
}

function renderEmailList(emails) {
    emailList.innerHTML = emails.map(createEmailItemHTML).join("");
    document.querySelectorAll(".email-item").forEach((item) => {
        item.addEventListener("click", () => selectEmail(item.dataset.messageId));
    });
}

function createEmailItemHTML(email) {
    const catClass = `badge-${email.category || "default"}`;
    const priClass = `badge-${email.priority || "default"}`;
    const reviewFlag = email.requires_human_review
        ? `<span class="badge badge-review">⚠ Review</span>`
        : "";
    return `
        <div class="email-item" data-message-id="${email.message_id}">
            <div class="email-item-sender">${escapeHtml(email.sender)}</div>
            <div class="email-item-subject">${escapeHtml(email.subject)}</div>
            <div class="email-item-meta">
                <div class="email-item-date">${formatDate(email.created_at)}</div>
                <div class="email-item-badges">
                    ${email.category ? `<span class="badge ${catClass}">${email.category}</span>` : ""}
                    ${email.priority ? `<span class="badge ${priClass}">${email.priority}</span>` : ""}
                    ${reviewFlag}
                </div>
            </div>
        </div>`;
}

// ── Email selection & detail ─────────────────────────────────────────────────

function selectEmail(messageId) {
    document.querySelectorAll(".email-item").forEach((i) => i.classList.remove("active"));
    const item = document.querySelector(`[data-message-id="${messageId}"]`);
    if (item) item.classList.add("active");
    loadEmailDetail(messageId);
}

async function loadEmailDetail(messageId) {
    try {
        detailEmpty.classList.add("hidden");
        detailContainer.classList.remove("hidden");
        processingStatus.classList.remove("hidden");
        agentOutput.classList.add("hidden");
        errorDetail.classList.add("hidden");

        const res = await apiFetch(`${API_BASE}/inbox/${messageId}`);
        if (!res.ok) throw new Error("Email not found");

        const email = await res.json();
        currentEmail = email;
        displayEmailDetail(email);

        processingStatus.classList.add("hidden");
        agentOutput.classList.remove("hidden");
    } catch (error) {
        processingStatus.classList.add("hidden");
        errorDetail.classList.remove("hidden");
        errorDetailText.textContent = error.message;
    }
}

function displayEmailDetail(email) {
    document.getElementById("detailSubject").textContent = email.subject || "(No subject)";
    document.getElementById("deleteBtn").onclick = () => deleteEmail(email.message_id);
    document.getElementById("detailSender").textContent = email.sender;
    document.getElementById("detailDate").textContent = formatDateTime(email.created_at);
    document.getElementById("detailMessageId").textContent = email.message_id;
    document.getElementById("detailBody").textContent = email.body;

    setBadge("detailCategory", email.category, "badge-default");
    setBadge("detailPriority", email.priority, "badge-default");

    const reviewBadge = document.getElementById("detailReview");
    if (email.category) {
        reviewBadge.textContent = email.requires_human_review ? "YES" : "NO";
        reviewBadge.className = `badge ${email.requires_human_review ? "badge-yes" : "badge-no"}`;
    } else {
        reviewBadge.textContent = "—";
        reviewBadge.className = "badge badge-default";
    }

    document.getElementById("detailDraft").textContent =
        email.draft_response || "(No response drafted)";
    document.getElementById("detailReasoning").textContent =
        email.reasoning || "(No reasoning provided)";

    const ctxSection = document.getElementById("contextSection");
    if (email.context) {
        ctxSection.classList.remove("hidden");
        document.getElementById("detailContext").textContent = email.context;
    } else {
        ctxSection.classList.add("hidden");
    }

    // Human review panel
    const reviewPanel = document.getElementById("reviewPanel");
    if (email.requires_human_review) {
        reviewPanel.classList.remove("hidden");
        loadReviewStatus(email);
    } else {
        reviewPanel.classList.add("hidden");
    }
}

// ── Human review inline panel ────────────────────────────────────────────────

async function loadReviewStatus(email) {
    const reviewForm = document.getElementById("reviewForm");
    const reviewStatus = document.getElementById("reviewStatus");

    // Pre-fill textarea with draft
    document.getElementById("editedResponse").value = email.draft_response || "";

    try {
        const res = await apiFetch(`${API_BASE}/review/${email.message_id}`);
        if (res.ok) {
            const review = await res.json();
            // Already reviewed
            reviewForm.classList.add("hidden");
            reviewStatus.classList.remove("hidden");
            const icon = review.decision === "approve" ? "✓ Approved & Sent" : "✗ Rejected";
            const cls = review.decision === "approve" ? "status-approved" : "status-rejected";
            reviewStatus.innerHTML = `
                <div class="review-done ${cls}">
                    <strong>${icon}</strong>
                    ${review.reviewer_note ? `<p>${escapeHtml(review.reviewer_note)}</p>` : ""}
                    <small>Reviewed at ${formatDateTime(review.reviewed_at)}</small>
                </div>`;
        } else {
            // Not yet reviewed — show form
            reviewForm.classList.remove("hidden");
            reviewStatus.classList.add("hidden");
            document.getElementById("approveBtn").onclick = () =>
                submitReview(email.message_id, "approve");
            document.getElementById("rejectBtn").onclick = () =>
                submitReview(email.message_id, "reject");
        }
    } catch (_) {
        reviewForm.classList.remove("hidden");
    }
}

async function submitReview(messageId, decision) {
    const editedResponse = document.getElementById("editedResponse").value.trim();
    const reviewerNote = document.getElementById("reviewerNote").value.trim();

    const confirmMsg =
        decision === "approve"
            ? "Approve and send this response to the customer?"
            : "Reject this email? No response will be sent.";
    if (!confirm(confirmMsg)) return;

    try {
        const res = await apiFetch(`${API_BASE}/review/${messageId}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ decision, edited_response: editedResponse, reviewer_note: reviewerNote }),
        });

        if (!res.ok) throw new Error((await res.json()).detail || "Review failed");

        // Refresh detail to show updated status
        loadEmailDetail(messageId);
        loadInbox();
        loadPendingCount();
    } catch (err) {
        alert("Error: " + err.message);
    }
}

// ── Delete ───────────────────────────────────────────────────────────────────

async function deleteEmail(messageId) {
    if (!confirm("Delete this email?")) return;
    try {
        await apiFetch(`${API_BASE}/inbox/${messageId}`, { method: "DELETE" });
        currentEmail = null;
        detailEmpty.classList.remove("hidden");
        detailContainer.classList.add("hidden");
        loadInbox();
    } catch (err) {
        alert("Error deleting: " + err.message);
    }
}

// ── Utilities ────────────────────────────────────────────────────────────────

function setBadge(id, value, fallbackClass) {
    const el = document.getElementById(id);
    if (value) {
        el.textContent = value;
        el.className = `badge badge-${value}`;
    } else {
        el.textContent = "—";
        el.className = `badge ${fallbackClass}`;
    }
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(d) {
    if (!d) return "";
    return new Date(d).toLocaleDateString("en-US", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}

function formatDateTime(d) {
    if (!d) return "";
    return new Date(d).toLocaleString("en-US", { year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

// ── Init ─────────────────────────────────────────────────────────────────────

loadInbox();
loadPendingCount();
setInterval(() => { loadInbox(); loadPendingCount(); }, 10000);
