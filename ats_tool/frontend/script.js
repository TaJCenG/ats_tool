const API_BASE = "http://localhost:8000";

let jobId = null;
let candidateId = null;

// Helper to show status
function setStatus(elementId, message, isError = false) {
    const el = document.getElementById(elementId);
    if (el) {
        el.textContent = message;
        el.style.color = isError ? "red" : "#7f8c8d";
    }
}

// Helper to update UI after successful JD creation
function handleJDResult(data) {
    jobId = data.id;
    document.getElementById("jobId").value = jobId;
    document.getElementById("jdResult").textContent = JSON.stringify(data.analysis, null, 2);
    setStatus("jdStatus", "JD analyzed successfully");
}

// Helper for resume result
function handleResumeResult(data) {
    candidateId = data.id;
    document.getElementById("candidateId").value = candidateId;
    document.getElementById("resumeResult").textContent = JSON.stringify(data.parsed, null, 2);
    setStatus("resumeStatus", "Resume parsed successfully");
}

// Helper for match result
function handleMatchResult(data) {
    document.getElementById("matchResult").textContent = JSON.stringify(data, null, 2);
    setStatus("matchStatus", "Match completed");
}

// Helper for optimize result
function handleOptimizeResult(data) {
    document.getElementById("optimizeResult").textContent = JSON.stringify({
        optimized: data.optimized,
        score: data.score
    }, null, 2);
    document.getElementById("formattedResume").textContent = data.formatted;
    setStatus("matchStatus", "Optimization completed");
}

// Analyze JD
document.getElementById("analyzeJD").addEventListener("click", async () => {
    const text = document.getElementById("jd").value;
    if (!text.trim()) {
        setStatus("jdStatus", "Please enter a job description", true);
        return;
    }
    setStatus("jdStatus", "Analyzing...");
    try {
        const res = await fetch(`${API_BASE}/jobs/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        handleJDResult(data);
    } catch (err) {
        setStatus("jdStatus", `Error: ${err.message}`, true);
        console.error(err);
    }
});

// Parse Resume
document.getElementById("parseResume").addEventListener("click", async () => {
    const text = document.getElementById("resume").value;
    if (!text.trim()) {
        setStatus("resumeStatus", "Please enter a resume", true);
        return;
    }
    setStatus("resumeStatus", "Parsing...");
    try {
        const res = await fetch(`${API_BASE}/candidates/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text })
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        handleResumeResult(data);
    } catch (err) {
        setStatus("resumeStatus", `Error: ${err.message}`, true);
        console.error(err);
    }
});

// Match
document.getElementById("matchBtn").addEventListener("click", async () => {
    if (!jobId || !candidateId) {
        setStatus("matchStatus", "Please analyze JD and resume first", true);
        return;
    }
    setStatus("matchStatus", "Matching...");
    try {
        const res = await fetch(`${API_BASE}/matches/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ job_id: jobId, candidate_id: candidateId })
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        handleMatchResult(data);
    } catch (err) {
        setStatus("matchStatus", `Error: ${err.message}`, true);
        console.error(err);
    }
});

// Optimize
document.getElementById("optimizeBtn").addEventListener("click", async () => {
    if (!jobId || !candidateId) {
        setStatus("matchStatus", "Please analyze JD and resume first", true);
        return;
    }
    setStatus("matchStatus", "Optimizing...");
    try {
        const res = await fetch(`${API_BASE}/optimize/?job_id=${jobId}&candidate_id=${candidateId}`, {
            method: "POST"
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        handleOptimizeResult(data);
    } catch (err) {
        setStatus("matchStatus", `Error: ${err.message}`, true);
        console.error(err);
    }
});

// Upload JD
document.getElementById("uploadJD").addEventListener("click", async () => {
    const fileInput = document.getElementById("jdFile");
    const file = fileInput.files[0];
    if (!file) {
        setStatus("jdStatus", "Please select a file", true);
        return;
    }
    setStatus("jdStatus", "Uploading and analyzing...");
    const formData = new FormData();
    formData.append("file", file);
    try {
        const res = await fetch(`${API_BASE}/jobs/upload`, {
            method: "POST",
            body: formData
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        handleJDResult(data);
    } catch (err) {
        setStatus("jdStatus", `Error: ${err.message}`, true);
        console.error(err);
    }
});

// Upload Resume
document.getElementById("uploadResume").addEventListener("click", async () => {
    const fileInput = document.getElementById("resumeFile");
    const file = fileInput.files[0];
    if (!file) {
        setStatus("resumeStatus", "Please select a file", true);
        return;
    }
    setStatus("resumeStatus", "Uploading and parsing...");
    const formData = new FormData();
    formData.append("file", file);
    try {
        const res = await fetch(`${API_BASE}/candidates/upload`, {
            method: "POST",
            body: formData
        });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        handleResumeResult(data);
    } catch (err) {
        setStatus("resumeStatus", `Error: ${err.message}`, true);
        console.error(err);
    }
});

document.getElementById("downloadPDF").addEventListener("click", async () => {
    if (!jobId || !candidateId) {
        alert("Please analyze and match first.");
        return;
    }
    try {
        const res = await fetch(`${API_BASE}/optimize/pdf/${jobId}/${candidateId}`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'optimized_resume.pdf';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        a.remove();
    } catch (err) {
        console.error("PDF download failed:", err);
        alert("Failed to download PDF.");
    }
});