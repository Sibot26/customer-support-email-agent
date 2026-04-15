/**
 * Human Review Queue page
 */

const API_BASE = "/api/v1";

let currentMessageId = null;

// ── Load pending list ────────────────────────────────────────────────────────

async function loadPending() {
    const res = await apiFetch(`${API_BASE}/review/pending`);
    const data = await res.json();
    const emails = data.emails || [];

    document.getElementById("pendingCount").textContent = emails.length;

    const emptyEl = document.getElementById("emptyPending");
    const listEl = document.getElementById("pendingList");

    if (emails.length === 0) {
        emptyEl.classList.remove("hidden");
        listEl.innerHTML = "";
        return;
    }

    emptyEl.classList.add("hidden");
    listEl.innerHTML = emails.map(emailItemHTML).join("");

    document.querySelectorAll(".email-item").forEach((item) => {
        item.addEventListener("click", () => selectEmail(item.dataset.messageId, emails));
    });
}

function emailItemHTML(email) {
    return `
        <div class="email-item" data-message-id="${email.message_id}">
            <div class="email-item-sender">${escapeHtml(email.sender)}</div>
            <div class="email-item-subject">${escapeHtml(email.subject)}</div>
            <div class="email-item-meta">
                <div class="email-item-date">${formatDate(email.created_at)}</div>
                <div class="email-item-badges">
                    <span class="badge badge-${email.category || "default"}">${email.category || ""}</span>
                    <span class="badge badge-${email.priority || "default"}">${email.priority || ""}</span>
                </div>
            </div>
        </div>`;
}

// ── Select & display ─────────────────────────────────────────────────────────

function selectEmail(messageId, emails) {
    currentMessageId = messageId;
    document.querySelectorAll(".email-item").forEach((i) => i.classList.remove("active"));
    document.querySelector(`[data-message-id="${messageId}"]`).classList.add("active");

    const email = emails.find((e) => e.message_id === messageId);
    if (email) showReviewDetail(email);
}

function showReviewDetail(email) {
    document.getElementById("reviewEmpty").classList.add("hidden");
    document.getElementById("reviewDetail").classList.remove("hidden");
    document.getElementById("rvResult").classList.add("hidden");

    document.getElementById("rvSubject").textContent = email.subject;
    document.getElementById("rvSender").textContent = email.sender;
    document.getElementById("rvDate").textContent = formatDateTime(email.created_at);
    document.getElementById("rvBody").textContent = email.body;
    document.getElementById("rvReasoning").textContent = email.reasoning || "(No reasoning)";
    document.getElementById("rvEditedResponse").value = email.draft_response || "";

    const catBadge = document.getElementById("rvCategory");
    catBadge.textContent = email.category || "—";

    const priBadge = document.getElementById("rvPriorityBadge");
    priBadge.textContent = email.priority || "—";
    priBadge.className = `badge badge-${email.priority || "default"}`;

    document.getElementById("rvNote").value = "";

    document.getElementById("rvApproveBtn").onclick = () => submitDecision(email.message_id, "approve");
    document.getElementById("rvRejectBtn").onclick = () => submitDecision(email.message_id, "reject");
}

// ── Submit decision ──────────────────────────────────────────────────────────

async function submitDecision(messageId, decision) {
    const editedResponse = document.getElementById("rvEditedResponse").value.trim();
    const reviewerNote = document.getElementById("rvNote").value.trim();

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

        const resultEl = document.getElementById("rvResult");
        resultEl.classList.remove("hidden");
        resultEl.className = `review-result ${decision === "approve" ? "status-approved" : "status-rejected"}`;
        resultEl.textContent =
            decision === "approve" ? "✓ Approved! Response sent to customer." : "✗ Rejected. No response sent.";

        // Remove from pending list after short delay
        setTimeout(() => { loadPending(); document.getElementById("reviewDetail").classList.add("hidden"); document.getElementById("reviewEmpty").classList.remove("hidden"); }, 1500);
    } catch (err) {
        alert("Error: " + err.message);
    }
}

// ── Utilities ────────────────────────────────────────────────────────────────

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
    return new Date(d).toLocaleString("en-US", { year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}

// ── Init ─────────────────────────────────────────────────────────────────────

loadPending();
setInterval(loadPending, 15000);
