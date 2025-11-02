const chatBox = document.getElementById("chatBox");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");
const modeSelect = document.getElementById("modeSelect");

function appendMessage(sender, text, type) {
    const msg = document.createElement("div");
    msg.classList.add("message", type);
    msg.innerHTML = `<strong>${sender}:</strong> ${text}`;
    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
    const message = userInput.value.trim();
    const mode = modeSelect.value;
    if (!message) return;

    appendMessage("Anda", message, "user");
    userInput.value = "";

    try {
        const res = await fetch("/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message, mode })
        });

        const data = await res.json();
        if (data.reply) appendMessage("AURION", data.reply, "bot");
        else appendMessage("Error", data.error, "system");

    } catch (error) {
        appendMessage("Error", error.message, "system");
    }
}

sendBtn.addEventListener("click", sendMessage);
userInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendMessage();
});

clearBtn.addEventListener("click", async () => {
    if (!confirm("Yakin ingin menghapus seluruh riwayat chat?")) return;
    await fetch("/reset", { method: "POST" });
    chatBox.innerHTML = "";
    appendMessage("System", "Riwayat chat dihapus ✅", "system");
});