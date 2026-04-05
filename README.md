# BGCut - AI Background Remover & Image Converter

BGCut is an intelligent, high-performance web application consisting of a **FastAPI backend** and a visually stunning **Static UI (HTML/CSS/JS)**. It provides users with free AI-powered background removal and a robust image format converter tool.

---

## 🌟 Key Features

1. **AI Background Removal**: Automatically detects subjects and removes backgrounds accurately within seconds using `rembg`.
2. **Background Replacer**: Replace transparent backgrounds with solid colors using our intuitive preset gradients or a custom color-picker.
3. **Format Converter**: Convert easily between standard Web formats (e.g. JPG to PNG, PNG to JPG).
4. **Mobile Handoff (QR Code)**: Don't want to use your laptop to post? Generate a secure QR code on the desktop and download the finished PNG straight to your mobile device (on the same local network).
5. **Dynamic Slider**: Compare the original and the processed image securely right in your browser via an interactive slider.

## 💻 Tech Stack

- **Frontend**: Vanilla HTML5, CSS3, ES6 JavaScript. No framework overhead.
- **Backend**: Python, FastAPI, Uvicorn Server.
- **AI Tooling**: `rembg` (U²-Net) and `Pillow`.

---

## 🚀 Setup Instructions

### Prerequisites
- **Python 3.8+** installed on your system.

### 1. Backend Setup

Open a terminal at the project root (`bg_remover`) and run the following to install all Python dependencies into a virtual environment:

```bash
# Create virtual environment
python -m venv .venv

# Upgrade PIP
.venv\Scripts\python -m pip install --upgrade pip

# Install requirements
.venv\Scripts\python -m pip install -r requirements.txt
```
> **Note**: `rembg` will download pre-trained machine learning models (approx 150–300MB) the very first time an image is processed.

**Start the Backend Server:**
```bash
# Enter the backend directory
cd backend

# Start server using the virtual environment
..\.venv\Scripts\python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000
```
*The backend will be available at `http://localhost:8000`.*

### 2. Frontend Setup

Open a second terminal window (keep the backend terminal running). To test the webpage directly, you need to boot up a local HTML server.

```bash
# Enter the frontend directory
cd frontend

# Start a simple HTTP server (from normal python installation)
python -m http.server 3000
```

*The frontend UI will now be available at `http://localhost:3000/`.*

---

## 📖 How to Use the App

1. Make sure **both** the backend and frontend terminals are running successfully.
2. Go to `http://localhost:3000/` in your web browser.
3. Drag & drop a PNG/JPG file, or click upload.
4. Let the AI process it. You can interact with the before/after slider once it finishes.
5. Hit **Download PNG** or **Get on Mobile 📱** to immediately transfer it!
6. To use the **Image format converter**, click the "All Tools" navigation link in the header.

---

### Troubleshooting
- **Frontend shows a directory listing**: Ensure you opened the second terminal and ran `cd frontend` before executing `python -m http.server 3000`. 
- **Dependencies taking forever to install**: Image processing ML models like `rembg` use heavy dependencies (PyTorch etc) which can take some time to download depending on your internet layout.


## Screenshots of UI
<img width="1729" height="460" alt="image" src="https://github.com/user-attachments/assets/f69dda44-b053-4685-a359-366430e53c37" />
<img width="1867" height="959" alt="image" src="https://github.com/user-attachments/assets/9fd7a21f-7818-40ef-90e7-3090f7376b6a" />
<img width="1857" height="955" alt="image" src="https://github.com/user-attachments/assets/f8c12415-4cdc-4d7c-81b5-4353e725c07e" />



## 👨‍💻 Author
Yash Gaikwad
