const statusText = document.getElementById("document-status");
const uploadArea = document.getElementById("upload-area");
const fileInput = document.getElementById("pdf-file");
const uploadBtn = document.getElementById("upload-btn");
const uploadFeedback = document.getElementById("upload-feedback");
const questionForm = document.getElementById("question-form");
const questionInput = document.getElementById("question");
const topKInput = document.getElementById("top-k");
const topKValue = document.getElementById("top-k-value");
const questionFeedback = document.getElementById("question-feedback");
const answerState = document.getElementById("answer-state");
const resultsContainer = document.getElementById("results");

let currentDocument = null;

function setLoading(enabled) {
    uploadBtn.disabled = enabled;
    questionForm.querySelector("button").disabled = enabled;
    uploadBtn.textContent = enabled ? "Working..." : "Upload document";
}

function updateDocumentStatus(documentName) {
    if (documentName) {
        statusText.textContent = `Loaded: ${documentName}`;
        answerState.textContent = "Ready to answer your questions.";
        currentDocument = documentName;
    } else {
        statusText.textContent = "No document loaded";
        answerState.textContent = "Upload a document to begin.";
        currentDocument = null;
    }
}

function showMessage(element, message, isError = false) {
    element.textContent = message;
    element.style.color = isError ? "#ff8b88" : "#c6d1ff";
}

function clearResults() {
    resultsContainer.innerHTML = "";
}

function renderResults(payload) {
    clearResults();

    if (!payload.answer_found) {
        resultsContainer.innerHTML = `<div class="no-results">${payload.message}</div>`;
        return;
    }

    payload.excerpts.forEach((excerpt, index) => {
        const card = document.createElement("div");
        card.className = "result-card";
        card.innerHTML = `
      <strong>Excerpt ${index + 1} • Relevance ${excerpt.relevance_score}</strong>
      <p>${excerpt.excerpt}</p>
    `;
        resultsContainer.appendChild(card);
    });
}

async function refreshStatus() {
    try {
        const response = await fetch("/status");
        const result = await response.json();
        if (response.ok) {
            updateDocumentStatus(result.document_name || null);
        } else {
            updateDocumentStatus(null);
        }
    } catch (error) {
        updateDocumentStatus(null);
    }
}

async function uploadDocument(file) {
    if (!file) {
        showMessage(uploadFeedback, "Please select a PDF file first.", true);
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);
    showMessage(uploadFeedback, "Uploading document...");

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData,
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed.");
        }

        updateDocumentStatus(data.document);
        showMessage(uploadFeedback, `Document uploaded with ${data.chunks_indexed} chunks indexed.`);
        clearResults();
        questionInput.focus();
    } catch (error) {
        showMessage(uploadFeedback, error.message, true);
    } finally {
        setLoading(false);
    }
}

async function submitQuestion(event) {
    event.preventDefault();
    const question = questionInput.value.trim();
    const topK = Number(topKInput.value);

    if (!currentDocument) {
        showMessage(questionFeedback, "Please upload a document first.", true);
        return;
    }

    if (!question) {
        showMessage(questionFeedback, "Enter a question to continue.", true);
        return;
    }

    setLoading(true);
    showMessage(questionFeedback, "Fetching answer...");

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question, top_k: topK }),
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to get answer.");
        }

        renderResults(data);
        showMessage(questionFeedback, "Answer fetched successfully.");
    } catch (error) {
        showMessage(questionFeedback, error.message, true);
    } finally {
        setLoading(false);
    }
}

uploadBtn.addEventListener("click", () => uploadDocument(fileInput.files[0]));
questionForm.addEventListener("submit", submitQuestion);

uploadArea.addEventListener("dragover", (event) => {
    event.preventDefault();
    uploadArea.classList.add("active");
});

uploadArea.addEventListener("dragleave", () => {
    uploadArea.classList.remove("active");
});

uploadArea.addEventListener("drop", (event) => {
    event.preventDefault();
    uploadArea.classList.remove("active");
    const file = event.dataTransfer.files[0];
    if (file && file.type === "application/pdf") {
        fileInput.files = event.dataTransfer.files;
        uploadDocument(file);
    } else {
        showMessage(uploadFeedback, "Please drop a valid PDF file.", true);
    }
});

fileInput.addEventListener("change", () => {
    uploadFeedback.textContent = "";
});

topKInput.addEventListener("input", () => {
    topKValue.textContent = topKInput.value;
});

refreshStatus();
