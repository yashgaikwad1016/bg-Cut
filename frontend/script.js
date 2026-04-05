const API_BASE = (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1" || !window.location.hostname)
  ? "http://localhost:8000"
  : `http://${window.location.hostname}:8000`;

const API_URL = `${API_BASE}/remove-bg`;
const MAX_MB = 10;
const MAX_BYTES = MAX_MB * 1024 * 1024;

const fileInput = document.getElementById("fileInput");
const dropZone = document.getElementById("dropZone");
const removeBtn = document.getElementById("removeBtn");
const downloadBtn = document.getElementById("downloadBtn");
const statusEl = document.getElementById("status");

const originalImg = document.getElementById("originalImg");
const outputImg = document.getElementById("outputImg");

const compare = document.getElementById("compare");
const compareBefore = document.getElementById("compareBefore");
const compareAfter = document.getElementById("compareAfter");
const sliderRow = document.getElementById("sliderRow");
const slider = document.getElementById("slider");
const handle = document.getElementById("handle");

const mobileBtn = document.getElementById("mobileBtn");
const qrModal = document.getElementById("qrModal");
const closeModal = document.querySelector(".close-modal");
const qrImage = document.getElementById("qrImage");

document.getElementById("yr").textContent = new Date().getFullYear();

let selectedFile = null;
let originalUrl = null;
let outputUrl = null;

function setStatus(msg) {
  statusEl.textContent = msg || "";
}

function resetOutput() {
  // hide previews
  outputImg.style.display = "none";
  outputImg.src = "";

  // download
  downloadBtn.style.display = "none";
  downloadBtn.removeAttribute("href");
  downloadBtn.removeAttribute("download");

  mobileBtn.style.display = "none";

  // compare
  compare.style.display = "none";
  sliderRow.style.display = "none";

  // revoke old output url
  if (outputUrl) URL.revokeObjectURL(outputUrl);
  outputUrl = null;
}

function showOriginalPreview(fileOrBlobUrl) {
  // revoke old original url
  if (originalUrl && originalUrl.startsWith("blob:")) URL.revokeObjectURL(originalUrl);

  originalUrl = typeof fileOrBlobUrl === "string"
    ? fileOrBlobUrl
    : URL.createObjectURL(fileOrBlobUrl);

  originalImg.src = originalUrl;
  originalImg.style.display = "block";

  compareBefore.src = originalUrl;
}

function setCompare(value) {
  const v = Number(value);
  compareAfter.style.clipPath = `inset(0 0 0 ${v}%)`;
  handle.style.left = `${v}%`;
}

async function removeBackground(file, backgroundColor) {
  const fd = new FormData();
  fd.append("file", file);

  // Add background color if provided
  if (backgroundColor) {
    fd.append("bg_color", backgroundColor);
  }

  const res = await fetch(API_URL, { method: "POST", body: fd });

  if (!res.ok) {
    const maybe = await res.json().catch(() => null);
    throw new Error(maybe?.error || "Failed to process image");
  }
  return await res.blob(); // image/png
}

function validateAndSetFile(file) {
  if (!file) return;

  const ok = (file.type === "image/png" || file.type === "image/jpeg");
  if (!ok) {
    setStatus("❌ Only PNG, JPG, JPEG allowed.");
    return;
  }
  if (file.size > MAX_BYTES) {
    setStatus(`❌ File too large. Max ${MAX_MB}MB.`);
    return;
  }

  selectedFile = file;
  resetOutput();
  setStatus(`✅ Selected: ${file.name}`);
  removeBtn.disabled = false;

  showOriginalPreview(file);
}

// Upload input
fileInput.addEventListener("change", (e) => {
  validateAndSetFile(e.target.files[0]);
});

// Drag & drop
dropZone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropZone.classList.add("dragover");
});
dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("dragover");
});
dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("dragover");
  const file = e.dataTransfer.files[0];
  validateAndSetFile(file);
});

// Remove BG
removeBtn.addEventListener("click", async () => {
  if (!selectedFile) return;

  removeBtn.disabled = true;
  setStatus("⏳ Removing background...");

  try {
    // Get selected background type and color
    const bgColor = currentBgType === 'color' ? colorPicker.value : null;

    const outBlob = await removeBackground(selectedFile, bgColor);

    outputUrl = URL.createObjectURL(outBlob);

    // show output preview
    outputImg.src = outputUrl;
    outputImg.style.display = "block";

    // compare UI
    compareAfter.src = outputUrl;
    compare.style.display = "block";
    sliderRow.style.display = "flex";
    slider.value = 50;
    setCompare(50);

    // download
    downloadBtn.href = outputUrl;
    downloadBtn.download = "background_removed.png";
    downloadBtn.style.display = "inline-flex";

    mobileBtn.style.display = "inline-flex";

    setStatus("✅ Done! Download your PNG.");
  } catch (err) {
    setStatus("❌ Error: " + err.message);
  } finally {
    removeBtn.disabled = false;
  }
});

// Compare slider
slider.addEventListener("input", (e) => setCompare(e.target.value));

// Color Picker Logic
const btnTransparent = document.getElementById('btnTransparent');
const btnColor = document.getElementById('btnColor');
const colorPicker = document.getElementById('colorPicker');
const colorPreview = document.querySelector('.color-preview');
const presetButtons = document.querySelectorAll('.preset-color');

let currentBgType = 'transparent'; // 'transparent' or 'color'

function setBgType(type) {
  currentBgType = type;
  if (type === 'transparent') {
    btnTransparent.classList.add('active');
    btnColor.classList.remove('active');
  } else {
    btnTransparent.classList.remove('active');
    btnColor.classList.add('active');
  }
}

// Transparent Button Click
btnTransparent.addEventListener('click', () => setBgType('transparent'));

// Color Picker Interaction
colorPicker.addEventListener('input', (e) => {
  setBgType('color');
  colorPreview.style.background = e.target.value;
});

colorPicker.addEventListener('click', () => {
  setBgType('color');
});

// Presets
presetButtons.forEach(btn => {
  btn.addEventListener('click', (e) => {
    e.preventDefault();
    const color = btn.dataset.color;
    colorPicker.value = color;
    colorPreview.style.background = color;
    setBgType('color');
  });
});

// FAQ Accordion
document.querySelectorAll('.faq-question').forEach(button => {
  button.addEventListener('click', () => {
    const faqItem = button.parentElement;
    const isActive = faqItem.classList.contains('active');

    // Close all other FAQ items
    document.querySelectorAll('.faq-item').forEach(item => {
      if (item !== faqItem) {
        item.classList.remove('active');
      }
    });

    // Toggle current item
    faqItem.classList.toggle('active');
  });
});

// Social proof upload button - scroll to top
const socialProofBtn = document.querySelector('.social-proof .btn--primary');
if (socialProofBtn) {
  socialProofBtn.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
    // Focus on file input after scroll
    setTimeout(() => {
      fileInput.click();
    }, 500);
  });
}


// Mobile Share Logic
mobileBtn.addEventListener("click", async () => {
  if (!selectedFile || !outputUrl) return;

  // Create a blob from the current output URL to send to backend
  // Since we already have the blob in memory (from removeBackground), we could use that.
  // But removeBackground returns a blob which we used to create createObjectURL.
  // We don't have the blob stored globally, only the URL.
  // So we'll fetch it from the object URL.

  try {
    mobileBtn.disabled = true;
    mobileBtn.textContent = "Generating...";

    const blob = await fetch(outputUrl).then(r => r.blob());

    const fd = new FormData();
    fd.append("file", blob, "processed.png");

    const res = await fetch(`${API_BASE}/share-mobile`, {
      method: "POST",
      body: fd
    });

    if (!res.ok) throw new Error("Failed to generate QR");

    const data = await res.json();

    qrImage.src = data.qr_code;
    qrModal.style.display = "flex";

  } catch (err) {
    alert("Error generating QR code: " + err.message);
  } finally {
    mobileBtn.disabled = false;
    mobileBtn.textContent = "Get on Mobile 📱";
  }
});

closeModal.addEventListener("click", () => {
  qrModal.style.display = "none";
});

window.addEventListener("click", (e) => {
  if (e.target == qrModal) {
    qrModal.style.display = "none";
  }
});
