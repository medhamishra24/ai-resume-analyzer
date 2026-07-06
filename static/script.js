const uploadBtn = document.getElementById("uploadBtn");
const loading = document.getElementById("loading");
const downloadBtn = document.getElementById("downloadBtn");

uploadBtn.addEventListener("click", async () => {

    const fileInput = document.getElementById("resumeFile");
    const jd = document.getElementById("jobDescription").value;
    const result = document.getElementById("result");

    if (fileInput.files.length === 0) {
        result.innerHTML = "<h3>⚠ Please select a Resume PDF.</h3>";
        return;
    }

    const formData = new FormData();

    formData.append("file", fileInput.files[0]);
    formData.append("job_description", jd);

    uploadBtn.disabled = true;
    uploadBtn.innerText = "Analyzing...";
    loading.style.display = "block";
    result.innerHTML = "";

    try {

        const response = await fetch("/upload-resume", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        loading.style.display = "none";
        uploadBtn.disabled = false;
        uploadBtn.innerText = "Analyze Resume";

        if (data.error) {
            result.innerHTML = `<h3>${data.error}</h3>`;
            return;
        }
        
        const scoreMatch = data.analysis.match(/Score:\s*(\d+)/i);
        const score = scoreMatch ? scoreMatch[1] : "0";

    result.innerHTML = `
<div class="result-card">

<h2>📄 ${data.filename}</h2>

<div class="score-circle">

    <div class="circle">
        <span>${score}%</span>
    </div>

    <h3>ATS Score</h3>

</div>

<div class="analysis-box">

${data.analysis
.replace(/ATS_SCORE:/g,"<h2>📊 ATS Score</h2>")
.replace(/MATCHED_SKILLS:/g,"<h2>✅ Skills Matched</h2>")
.replace(/MISSING_SKILLS:/g,"<h2>❌ Missing Skills</h2>")
.replace(/STRENGTHS:/g,"<h2>💪 Strengths</h2>")
.replace(/WEAKNESSES:/g,"<h2>⚠ Weaknesses</h2>")
.replace(/SUGGESTIONS:/g,"<h2>💡 Suggestions</h2>")
.replace(/INTERVIEW_QUESTIONS:/g,"<h2>🎤 Interview Questions</h2>")
.replace(/\n/g,"<br>")
}
</div>

</div>
`;
downloadBtn.style.display = "block";

        result.scrollIntoView({
            behavior: "smooth"
        });

    } catch (err) {

        loading.style.display = "none";
        uploadBtn.disabled = false;
        uploadBtn.innerText = "Analyze Resume";

        result.innerHTML = `
        <h3>❌ Something went wrong.</h3>
        <p>${err}</p>
        `;
    }

});

downloadBtn.addEventListener("click", () => {
    window.open("/download-report", "_blank");
});