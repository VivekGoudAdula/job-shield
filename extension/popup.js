document.getElementById("scan").addEventListener("click", async () => {
    const scanBtn = document.getElementById("scan");
    const loader = document.getElementById("loader");
    const btnText = document.getElementById("btn-text");
    const resultsArea = document.getElementById("results-area");
    const progressFill = document.getElementById("progress-fill");
    const riskPercentage = document.getElementById("risk-percentage");
    const stText = document.getElementById("st-text");
    const statusContainer = document.getElementById("status-container");
    const riskDescription = document.getElementById("risk-description");

    // UI Feedback: Loading state
    scanBtn.disabled = true;
    loader.style.display = "block";
    btnText.textContent = "Analyzing...";
    resultsArea.style.display = "none";

    try {
        let [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

        const results = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            function: getPageText
        });

        const pageText = results[0].result;

        const response = await fetch("http://127.0.0.1:5000/predict", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ text: pageText })
        });

        if (!response.ok) throw new Error("API Offline");

        const data = await response.json();

        // Calculate risk
        const riskProb = data.scam_probability;
        const riskPercent = Math.round(riskProb * 100);

        // Display results
        resultsArea.style.display = "block";
        progressFill.style.width = riskPercent + "%";
        riskPercentage.textContent = riskPercent + "%";

        /** 
         * LOGIC CALIBRATION FOR BALANCED AI
         * 1:1 models are much more sensitive to "scammy" words.
         * Anything over 45% = DANGER
         * Anything over 22% = WARNING
         */
        if (riskProb >= 0.45) {
            statusContainer.className = "status-badge danger";
            stText.textContent = "🚨 High Scam Risk!";
            progressFill.style.background = "#ef4444";
            riskDescription.innerHTML = "This job contains <strong>very high scam markers</strong>. We strongly advise against sharing personal or payment information.";
        } else if (riskProb >= 0.22) {
            statusContainer.className = "status-badge warning";
            stText.textContent = "⚠️ Use Professional Caution";
            progressFill.style.background = "#f59e0b";
            riskDescription.innerHTML = "Moderate suspicious risk. This posting may use non-standard language. Verify the recruiter through official channels.";
        } else {
            statusContainer.className = "status-badge safe";
            stText.textContent = "✅ Verified Professional";
            progressFill.style.background = "#10b981";
            riskDescription.innerHTML = "Clean score. Posting appears to follow standard professional industry standards.";
        }

    } catch (error) {
        console.error("JobShield Error:", error);
        resultsArea.style.display = "block";
        stText.textContent = "Error: API Connection Failed";
        riskDescription.textContent = "Please ensure the JobShield server is running on your machine.";
    } finally {
        scanBtn.disabled = false;
        loader.style.display = "none";
        btnText.textContent = "Scan Again";
    }
});

function getPageText() {
    /** 
     * Target content areas mostly likely to hold job specifics
     */
    return document.body.innerText;
}