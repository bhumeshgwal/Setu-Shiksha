// Grab the elements we need from the page
const pdfInput = document.getElementById("pdfInput");
const uploadBtn = document.getElementById("uploadBtn");
const statusText = document.getElementById("statusText");

// When the button is clicked, run this
uploadBtn.addEventListener("click", async () => {

  const file = pdfInput.files[0];

  if (!file) {
    statusText.textContent = "Please select a PDF first.";
    return;
  }

  statusText.textContent = "Reading your lecture... this can take 10-20 seconds.";
  uploadBtn.disabled = true;

  // FormData is how you send a file over fetch — think of it as an envelope for files
  const formData = new FormData();
  formData.append("pdf_file", file);

  try {
    // Send the file to our Flask backend at /upload
    const response = await fetch("/upload", {
      method: "POST",
      body: formData
    });

    const data = await response.json();

    if (data.error) {
      statusText.textContent = data.error;
      uploadBtn.disabled = false;
      return;
    }

    // Save the result in the browser's memory (localStorage)
    // so the next page (results.html) can read it
    localStorage.setItem("englishSummary", data.english);
    localStorage.setItem("hindiSummary", data.hindi);

    // Go to the results page
    window.location.href = "/results";

  } catch (err) {
    statusText.textContent = "Something went wrong. Try again.";
    uploadBtn.disabled = false;
    console.error(err);
  }
});
