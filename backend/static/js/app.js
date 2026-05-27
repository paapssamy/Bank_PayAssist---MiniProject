/**
 * Global Bank PayAssist - Web Chat Frontend
 * Vanilla JS — no build tools required.
 */

// =============== STATE ===============
const state = {
    token: null,
    userName: "",
    sessionId: "session_" + Date.now(),
    typingStart: null,
    corrections: 0,
    previousInputLength: 0,
    isLoading: false,
};

// =============== DOM REFS ===============
let loginView, chatView;
let loginEmail, loginPassword, loginBtn, loginError;
let messagesContainer, chatInput, sendBtn, sendIcon, sendSpinner;
let userNameDisplay, logoutBtn;

// =============== INIT ===============
document.addEventListener("DOMContentLoaded", () => {
    // Cache DOM elements
    loginView = document.getElementById("login-view");
    chatView = document.getElementById("chat-view");
    loginEmail = document.getElementById("login-email");
    loginPassword = document.getElementById("login-password");
    loginBtn = document.getElementById("login-btn");
    loginError = document.getElementById("login-error");
    messagesContainer = document.getElementById("messages-container");
    chatInput = document.getElementById("chat-input");
    sendBtn = document.getElementById("send-btn");
    sendIcon = document.getElementById("send-icon");
    sendSpinner = document.getElementById("send-spinner");
    userNameDisplay = document.getElementById("user-name-display");
    logoutBtn = document.getElementById("logout-btn");

    // Event listeners
    loginBtn.addEventListener("click", handleLogin);
    loginPassword.addEventListener("keydown", (e) => {
        if (e.key === "Enter") handleLogin();
    });
    loginEmail.addEventListener("keydown", (e) => {
        if (e.key === "Enter") loginPassword.focus();
    });
    sendBtn.addEventListener("click", handleSend);
    chatInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !state.isLoading) handleSend();
    });
    chatInput.addEventListener("input", handleTypingMetadata);
    logoutBtn.addEventListener("click", handleLogout);

    // Quick reply buttons
    document.querySelectorAll(".quick-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            chatInput.value = btn.dataset.msg;
            state.typingStart = Date.now() - 2000;
            state.corrections = 0;
            state.previousInputLength = btn.dataset.msg.length;
            handleSend();
        });
    });

    // Restore session from localStorage
    const savedToken = localStorage.getItem("gb_token");
    const savedName = localStorage.getItem("gb_userName");
    if (savedToken && savedName) {
        state.token = savedToken;
        state.userName = savedName;
        showChatView();
    }
});

// =============== VIEW SWITCHING ===============
function showLoginView() {
    loginView.classList.add("active");
    chatView.classList.remove("active");
}

function showChatView() {
    loginView.classList.remove("active");
    chatView.classList.add("active");
    userNameDisplay.textContent = state.userName;

    if (messagesContainer.children.length === 0) {
        addBotMessage(
            "Welcome to Global Bank PayAssist!\n\n" +
            "I can help you with:\n" +
            "\u2022 Check your account balance\n" +
            "\u2022 Transfer money to beneficiaries\n" +
            "\u2022 Pay utility bills\n" +
            "\u2022 View transaction history\n" +
            "\u2022 Schedule recurring payments\n\n" +
            "Type your request or tap a quick reply below.",
            null,
            null
        );
    }
    chatInput.focus();
}

// =============== LOGIN ===============
async function handleLogin() {
    const email = loginEmail.value.trim();
    const password = loginPassword.value.trim();

    if (!email || !password) {
        showLoginError("Please enter both email and password.");
        return;
    }

    loginBtn.disabled = true;
    loginBtn.textContent = "Logging in...";
    hideLoginError();

    try {
        const res = await apiPost("/api/users/login", { email, password });

        if (res.success) {
            state.token = res.token;
            state.userName = res.name;
            localStorage.setItem("gb_token", res.token);
            localStorage.setItem("gb_userName", res.name);
            showChatView();
        } else {
            showLoginError(res.message || "Login failed.");
        }
    } catch (err) {
        showLoginError("Connection error. Is the server running?");
    }

    loginBtn.disabled = false;
    loginBtn.textContent = "Login";
}

function showLoginError(msg) {
    loginError.textContent = msg;
    loginError.style.display = "block";
}

function hideLoginError() {
    loginError.style.display = "none";
}

// =============== LOGOUT ===============
function handleLogout() {
    state.token = null;
    state.userName = "";
    state.sessionId = "session_" + Date.now();
    localStorage.removeItem("gb_token");
    localStorage.removeItem("gb_userName");
    messagesContainer.innerHTML = "";
    showLoginView();
}

// =============== TYPING METADATA (for BPS) ===============
function handleTypingMetadata() {
    const currentLength = chatInput.value.length;

    // Start timing on first keystroke
    if (!state.typingStart && currentLength > 0) {
        state.typingStart = Date.now();
    }

    // Detect backspace/deletion as a correction
    if (currentLength < state.previousInputLength) {
        state.corrections++;
    }

    state.previousInputLength = currentLength;
}

// =============== SEND MESSAGE ===============
async function handleSend() {
    const message = chatInput.value.trim();
    if (!message || state.isLoading) return;

    // Calculate typing metadata
    const typingDuration = state.typingStart
        ? (Date.now() - state.typingStart) / 1000
        : 5;
    const typingSpeed = Math.round(
        message.length / Math.max(typingDuration, 0.5)
    );

    const metadata = {
        typingSpeed: typingSpeed,
        corrections: state.corrections,
        messageLength: message.length,
    };

    // Show user message
    addUserMessage(message);

    // Reset input and typing state
    chatInput.value = "";
    state.typingStart = null;
    state.corrections = 0;
    state.previousInputLength = 0;

    setLoading(true);

    try {
        const res = await apiPost("/api/chat/message", {
            message: message,
            sessionId: state.sessionId,
            metadata: metadata,
        });

        if (res.success) {
            addBotMessage(
                res.response,
                res.nlp,
                res.data ? res.data.bpsResult : null,
                res.bpsAlert
            );
        } else {
            addBotMessage(
                res.message || "Something went wrong.",
                null,
                null,
                false,
                true
            );
        }
    } catch (err) {
        addBotMessage(
            "Sorry, I'm having trouble connecting. Please try again.",
            null,
            null,
            false,
            true
        );
    }

    setLoading(false);
    chatInput.focus();
}

// =============== MESSAGE RENDERING ===============
function addUserMessage(text) {
    const row = document.createElement("div");
    row.className = "msg-row user";

    const bubble = document.createElement("div");
    bubble.className = "bubble user";

    const msgText = document.createElement("div");
    msgText.className = "msg-text";
    msgText.textContent = text;

    const timeText = document.createElement("div");
    timeText.className = "msg-time";
    timeText.textContent = formatTime(new Date());

    bubble.appendChild(msgText);
    bubble.appendChild(timeText);
    row.appendChild(bubble);
    messagesContainer.appendChild(row);
    scrollToBottom();
}

function addBotMessage(text, nlp, bpsResult, bpsAlert, isError) {
    const row = document.createElement("div");
    row.className = "msg-row bot";

    const bubble = document.createElement("div");
    bubble.className = "bubble bot" + (isError ? " error" : "");

    // Message text
    const msgText = document.createElement("div");
    msgText.className = "msg-text";
    msgText.textContent = text;
    bubble.appendChild(msgText);

    // NLP Intent Badge
    if (nlp && nlp.intent) {
        const badge = document.createElement("div");
        badge.className = "intent-badge";
        const pct = Math.round((nlp.confidence || 0) * 100);
        badge.textContent = "\uD83E\uDDE0 " + nlp.intent + " (" + pct + "%)";
        bubble.appendChild(badge);
    }

    // BPS Risk Badge
    if (bpsResult) {
        const bpsBadge = document.createElement("div");
        bpsBadge.className = "bps-badge " + (bpsResult.riskLevel || "low");

        const title = document.createElement("div");
        title.className = "bps-badge-title";
        title.textContent =
            "\uD83D\uDEE1\uFE0F BPS Risk: " +
            bpsResult.compositeScore +
            "/100";
        bpsBadge.appendChild(title);

        const detail = document.createElement("div");
        detail.className = "bps-badge-detail";
        detail.textContent =
            "Level: " +
            (bpsResult.riskLevel || "").toUpperCase() +
            " | Action: " +
            (bpsResult.action || "");
        bpsBadge.appendChild(detail);

        if (bpsResult.details) {
            const scores = document.createElement("div");
            scores.className = "bps-badge-scores";
            scores.textContent =
                "Typing: " +
                bpsResult.details.typingPatternScore +
                " | Urgency: " +
                bpsResult.details.languageUrgencyScore +
                " | Anomaly: " +
                bpsResult.details.transactionAnomalyScore +
                " | Session: " +
                bpsResult.details.sessionBehaviorScore;
            bpsBadge.appendChild(scores);
        }

        bubble.appendChild(bpsBadge);
    }

    // Timestamp
    const timeText = document.createElement("div");
    timeText.className = "msg-time";
    timeText.textContent = formatTime(new Date());
    bubble.appendChild(timeText);

    row.appendChild(bubble);
    messagesContainer.appendChild(row);
    scrollToBottom();
}

// =============== HELPERS ===============
function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function formatTime(date) {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function setLoading(loading) {
    state.isLoading = loading;
    sendBtn.disabled = loading;
    chatInput.disabled = loading;
    sendIcon.style.display = loading ? "none" : "inline";
    sendSpinner.style.display = loading ? "inline-block" : "none";
}

// =============== API LAYER ===============
async function apiPost(path, body) {
    const headers = { "Content-Type": "application/json" };
    if (state.token) {
        headers["Authorization"] = "Bearer " + state.token;
    }
    const response = await fetch(path, {
        method: "POST",
        headers: headers,
        body: JSON.stringify(body),
    });
    if (response.status === 401) {
        handleLogout();
        throw new Error("Session expired");
    }
    return response.json();
}
