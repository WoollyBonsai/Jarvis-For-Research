document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("command-input");
    const sendBtn = document.getElementById("send-btn");
    const outputArea = document.getElementById("output-area");
    const loadingOverlay = document.getElementById("loading");

    // Controls
    const modelSelect = document.getElementById("model");
    const depthInput = document.getElementById("depth");
    const verbositySelect = document.getElementById("verbosity");

    const executeResearch = async () => {
        const prompt = input.value.trim();
        if (!prompt) return;

        // Clear input and show loading
        input.value = "";
        loadingOverlay.classList.remove("hidden");
        
        // Show command in output area
        if (outputArea.querySelector('.placeholder-text')) {
            outputArea.innerHTML = "";
        }
        
        const commandEl = document.createElement("div");
        commandEl.innerHTML = `<br><span style="color: #4ade80; font-family: monospace;">ARO></span> ${prompt}<br><br>`;
        outputArea.appendChild(commandEl);
        outputArea.scrollTop = outputArea.scrollHeight;

        try {
            const response = await fetch("/api/research", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    prompt: prompt,
                    depth: parseInt(depthInput.value),
                    model: modelSelect.value,
                    verbosity: verbositySelect.value
                })
            });

            const data = await response.json();
            
            if (data.status === "success") {
                const resultEl = document.createElement("div");
                resultEl.classList.add("markdown-body");
                resultEl.innerHTML = marked.parse(data.markdown);
                outputArea.appendChild(resultEl);
            } else {
                const errEl = document.createElement("div");
                errEl.style.color = "#ef4444";
                errEl.innerText = `Error: ${data.message}`;
                outputArea.appendChild(errEl);
            }
        } catch (error) {
            const errEl = document.createElement("div");
            errEl.style.color = "#ef4444";
            errEl.innerText = `Network Error: ${error.message}`;
            outputArea.appendChild(errEl);
        } finally {
            loadingOverlay.classList.add("hidden");
            outputArea.scrollTop = outputArea.scrollHeight;
        }
    };

    sendBtn.addEventListener("click", executeResearch);
    input.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            executeResearch();
        }
    });
});
