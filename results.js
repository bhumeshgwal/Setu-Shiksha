// Pull the saved summary out of localStorage (set by upload.js)
const englishSummary = localStorage.getItem("englishSummary") || "No summary found.";
const hindiSummary = localStorage.getItem("hindiSummary") || "कोई सारांश नहीं मिला।";

// Put the text on the page
document.getElementById("englishText").textContent = englishSummary;
document.getElementById("hindiText").textContent = hindiSummary;

// ---------- AUDIO: Web Speech API (built into the browser, free, no backend needed) ----------

const playEnglishBtn = document.getElementById("playEnglish");
const playHindiBtn = document.getElementById("playHindi");

playEnglishBtn.addEventListener("click", () => {
  speakText(englishSummary, "en-IN");
});

playHindiBtn.addEventListener("click", () => {
  speakText(hindiSummary, "hi-IN");
});

// This function does the actual talking
function speakText(text, langCode) {
  // Stop any speech that's currently playing first
  window.speechSynthesis.cancel();

  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = langCode;   // "en-IN" for English, "hi-IN" for Hindi
  utterance.rate = 1;          // normal speed

  window.speechSynthesis.speak(utterance);
}
