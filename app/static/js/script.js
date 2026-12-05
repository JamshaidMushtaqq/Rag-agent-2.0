
const pdfInput = document.getElementById("pdfFile");
const uploadBtn = document.getElementById("uploadBtn");
const uploadResult = document.getElementById("uploadResult");

const questionInput = document.getElementById("question");
const askBtn = document.getElementById("askBtn");
const chatArea = document.getElementById("chatArea");
const sourcesBox = document.getElementById("sources");

let lastAnswer = "";
let uploadedFileName = "";

// Show notification
function showStatus(element, message, isError = false) {
    element.classList.remove("hidden");
    element.textContent = message;
    element.style.color = isError ? "#f87171" : "#4ade80";
}

// PDF upload
async function uploadPDF() {
    const file = pdfInput.files[0];

    if (!file) {
        alert("Please select a PDF file first.");
        return;
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        alert("Only PDF files are allowed.");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    uploadBtn.disabled = true;
    uploadBtn.textContent = "Processing PDF...";

    showStatus(uploadResult, "Uploading and processing your document...");

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed.");
        }

        uploadedFileName = data.filename;

        const message =
            `${data.message}\n` +
            `File: ${data.filename}\n` +
            `Pages: ${data.total_pages ?? "Already indexed"}\n` +
            `Chunks: ${data.total_chunks ?? "Already indexed"}\n` +
            `New vectors: ${data.vectors_stored}`;

        showStatus(uploadResult, message);

    } catch (error) {
        showStatus(uploadResult, error.message, true);
    } finally {
        uploadBtn.disabled = false;
        uploadBtn.textContent = "Upload Document";
    }
}

// Add chat message
function addMessage(sender, message) {
    const messageDiv = document.createElement("div");

    messageDiv.className =
        sender === "user"
            ? "chat-message user"
            : "chat-message assistant";

    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = sender === "user" ? "You" : "AI Agent";

    const content = document.createElement("div");
    content.className = "message-content";
    content.textContent = message;

    messageDiv.appendChild(label);
    messageDiv.appendChild(content);

    chatArea.appendChild(messageDiv);
    chatArea.scrollTop = chatArea.scrollHeight;

    return content;
}

// Ask AI
async function askQuestion() {
    const question = questionInput.value.trim();

    if (!question) {
        alert("Please enter a question.");
        return;
    }

    const emptyState = document.getElementById("emptyState");

    if (emptyState) {
        emptyState.remove();
    }

    addMessage("user", question);

    questionInput.value = "";

    askBtn.disabled = true;
    askBtn.textContent = "Thinking...";

    const answerElement = addMessage(
        "assistant",
        "AI Agent is searching your documents and generating an answer..."
    );

    sourcesBox.classList.add("hidden");

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Something went wrong.");
        }

        lastAnswer = data.answer || "No answer generated.";

        answerElement.textContent = lastAnswer;

        displaySources(data.sources || []);

        const copyButton = document.createElement("button");
        copyButton.className = "copy-btn";
        copyButton.textContent = "Copy answer";

        copyButton.addEventListener("click", async () => {
            try {
                await navigator.clipboard.writeText(lastAnswer);
                copyButton.textContent = "Copied!";
            } catch {
                copyButton.textContent = "Copy failed";
            }
        });

        answerElement.parentElement.appendChild(copyButton);

    } catch (error) {
        answerElement.textContent = "Error: " + error.message;
    } finally {
        askBtn.disabled = false;
        askBtn.textContent = "Ask AI";
        chatArea.scrollTop = chatArea.scrollHeight;
    }
}

// Display PDF sources
function displaySources(sources) {
    const sourceList = document.getElementById("sourceList");

    sourceList.replaceChildren();

    if (!sources.length) {
        sourcesBox.classList.add("hidden");
        return;
    }

    sources.forEach(source => {
        const item = document.createElement("li");

        item.textContent =
            `${source.source || "Document"} — Page ${source.page ?? "N/A"}`;

        sourceList.appendChild(item);
    });

    sourcesBox.classList.remove("hidden");
}

// Enter key to ask question
questionInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();

        if (!askBtn.disabled) {
            askQuestion();
        }
    }
});

// Drag and drop PDF
const uploadArea = document.getElementById("uploadArea");

uploadArea.addEventListener("dragover", function(event) {
    event.preventDefault();
    uploadArea.classList.add("drag-over");
});

uploadArea.addEventListener("dragleave", function() {
    uploadArea.classList.remove("drag-over");
});

uploadArea.addEventListener("drop", function(event) {
    event.preventDefault();
    uploadArea.classList.remove("drag-over");

    const file = event.dataTransfer.files[0];

    if (file && file.type === "application/pdf") {
        pdfInput.files = event.dataTransfer.files;
        document.getElementById("fileName").textContent = file.name;
    } else {
        alert("Please drop a valid PDF file.");
    }
});

// Show selected PDF name
pdfInput.addEventListener("change", function() {
    const file = pdfInput.files[0];

    document.getElementById("fileName").textContent =
        file ? file.name : "No file selected";
});

// New chat
document.getElementById("newChatBtn").addEventListener("click", function() {
    chatArea.replaceChildren();

    const emptyState = document.createElement("div");
    emptyState.id = "emptyState";
    emptyState.className = "empty-state";

    const icon = document.createElement("div");
    icon.className = "big-icon";
    icon.textContent = "✦";

    const heading = document.createElement("h3");
    heading.textContent = "Start a new conversation";

    const paragraph = document.createElement("p");
    paragraph.textContent =
        "Ask questions about your uploaded documents and get AI-powered answers.";

    emptyState.append(icon, heading, paragraph);
    chatArea.appendChild(emptyState);

    sourcesBox.classList.add("hidden");
    lastAnswer = "";
});

// Suggested question
document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", function() {
        questionInput.value = this.dataset.question;
        questionInput.focus();
    });
});
