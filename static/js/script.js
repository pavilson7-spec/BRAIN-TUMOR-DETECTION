const fileInput = document.getElementById("fileInput");

if (fileInput) {
  const previewImg = document.getElementById("previewImg");
  const emptyBox = document.getElementById("emptyBox");
  const predictBtn = document.getElementById("predictBtn");
  const btnText = document.getElementById("btnText");
  const statusEl = document.getElementById("status");
  const outputEl = document.getElementById("output");
  const noteEl = document.getElementById("note");
  const pill = document.getElementById("pill");

  let selectedFile = null;
  let previewUrl = null;

  const resetResult = () => {
    statusEl.textContent = "";
    outputEl.textContent = "";
    noteEl.textContent = "";
    pill.style.display = "none";
  };

  const resetPreview = () => {
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
      previewUrl = null;
    }

    previewImg.removeAttribute("src");
    previewImg.style.display = "none";
    emptyBox.style.display = "grid";
  };

  fileInput.addEventListener("change", () => {
    selectedFile = fileInput.files && fileInput.files[0] ? fileInput.files[0] : null;

    if (!selectedFile) {
      predictBtn.disabled = true;
      resetPreview();
      resetResult();
      return;
    }

    resetPreview();
    previewUrl = URL.createObjectURL(selectedFile);
    previewImg.src = previewUrl;
    previewImg.style.display = "block";
    emptyBox.style.display = "none";
    predictBtn.disabled = false;
    resetResult();
  });

  predictBtn.addEventListener("click", async () => {
    if (!selectedFile) {
      statusEl.textContent = "Please upload an image first.";
      return;
    }

    predictBtn.disabled = true;
    btnText.textContent = "Predicting...";
    statusEl.textContent = "Model is analyzing the image...";
    outputEl.textContent = "";
    noteEl.textContent = "";
    pill.style.display = "none";

    const formData = new FormData();
    formData.append("image", selectedFile);

    try {
      const res = await fetch("/predict", {
        method: "POST",
        body: formData,
      });

      const contentType = res.headers.get("content-type") || "";
      const data = contentType.includes("application/json")
        ? await res.json()
        : { error: await res.text() };

      if (!res.ok) {
        statusEl.textContent = "Error";
        outputEl.textContent = data.error || "Something went wrong";
        return;
      }

      statusEl.textContent = "";
      outputEl.textContent = data.result;
      pill.style.display = "inline-flex";
      pill.textContent = "Done";

      if ((data.result || "").toLowerCase().includes("tumor")) {
        noteEl.textContent =
          "Note: This is an ML prediction. Please consult a doctor for confirmation.";
      } else {
        noteEl.textContent =
          "Note: This is an ML prediction. Please consult a doctor if symptoms exist.";
      }
    } catch (err) {
      console.error(err);
      statusEl.textContent = "Error: Backend not running or network issue";
    } finally {
      predictBtn.disabled = false;
      btnText.textContent = "Predict";
    }
  });
}
