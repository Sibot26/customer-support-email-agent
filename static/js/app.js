/**
 * Email Agent Tester - Mock Email Form
 */

const API_BASE = "/api/v1";

// DOM Elements
const emailForm = document.getElementById("emailForm");
const senderInput = document.getElementById("sender");
const subjectInput = document.getElementById("subject");
const bodyInput = document.getElementById("body");
const processingSpinner = document.getElementById("processingSpinner");
const resultsContainer = document.getElementById("resultsContainer");
const emptyState = document.getElementById("emptyState");
const errorContainer = document.getElementById("errorContainer");
const errorText = document.getElementById("errorText");

// Template buttons
const templateButtons = document.querySelectorAll(".template-btn");

// Load mock emails
let mockEmails = [];

async function loadMockEmails() {
    try {
        const response = await apiFetch(`${API_BASE}/inbox/mock-emails/list`);
        mockEmails = await response.json();
        setupTemplateButtons();
    } catch (error) {
        console.error("Failed to load mock emails:", error);
    }
}

function setupTemplateButtons() {
    templateButtons.forEach((btn) => {
        btn.addEventListener("click", () => {
            const templateId = btn.dataset.template;
            const template = mockEmails.find((m) => m.id === templateId);
            if (template) {
                senderInput.value = template.sender;
                subjectInput.value = template.subject;
                bodyInput.value = template.body;
            }
        });
    });
}

// Form submission
emailForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    await submitEmail();
});

async function submitEmail() {
    const sender = senderInput.value.trim();
    const subject = subjectInput.value.trim();
    const body = bodyInput.value.trim();

    if (!sender || !subject || !body) {
        showError("All fields are required");
        return;
    }

    try {
        // Show loading state
        processingSpinner.classList.remove("hidden");
        resultsContainer.classList.add("hidden");
        emptyState.classList.add("hidden");
        errorContainer.classList.add("hidden");

        // Call API
        const response = await apiFetch(`${API_BASE}/email/process`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                sender,
                subject,
                body,
            }),
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || "Failed to process email");
        }

        const result = await response.json();

        // Display results
        displayResults(result);

        // Hide loading state
        processingSpinner.classList.add("hidden");
        resultsContainer.classList.remove("hidden");
        emptyState.classList.add("hidden");
        errorContainer.classList.add("hidden");
    } catch (error) {
        processingSpinner.classList.add("hidden");
        showError(error.message);
    }
}

function displayResults(result) {
    // Category
    const categoryBadge = document.getElementById("categoryBadge");
    categoryBadge.textContent = result.category || "UNKNOWN";
    categoryBadge.className = `badge badge-${result.category}`;

    // Priority
    const priorityBadge = document.getElementById("priorityBadge");
    priorityBadge.textContent = result.priority || "MEDIUM";
    priorityBadge.className = `badge badge-${result.priority}`;

    // Review Required
    const reviewBadge = document.getElementById("reviewBadge");
    reviewBadge.textContent = result.requires_human_review ? "YES" : "NO";
    reviewBadge.className = `badge ${
        result.requires_human_review ? "badge-yes" : "badge-no"
    }`;

    // Draft Response
    const draftResponse = document.getElementById("draftResponse");
    draftResponse.textContent = result.draft_response || "No response generated";

    // Reasoning
    const reasoning = document.getElementById("reasoning");
    reasoning.textContent = result.reasoning || "No reasoning provided";
}

function showError(message) {
    processingSpinner.classList.add("hidden");
    errorContainer.classList.remove("hidden");
    errorText.textContent = message;
    resultsContainer.classList.add("hidden");
    emptyState.classList.add("hidden");
}

// Initialize
loadMockEmails();
