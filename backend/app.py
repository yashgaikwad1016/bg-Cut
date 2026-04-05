from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse, FileResponse, HTMLResponse
from PIL import Image
from rembg import remove
from typing import Optional
import io
import os
import uuid
import socket
import qrcode
import base64
from fastapi.staticfiles import StaticFiles

app = FastAPI()

# Ensure the static/shared directory exists for mobile uploads
os.makedirs(os.path.join("static", "shared"), exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # put your frontend domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_MB = 10
MAX_BYTES = MAX_FILE_MB * 1024 * 1024

@app.post("/remove-bg")
async def remove_bg(file: UploadFile = File(...), bg_color: Optional[str] = Form(None)):
    try:
        content = await file.read()

        if len(content) > MAX_BYTES:
            return JSONResponse(
                {"error": f"File too large. Max allowed is {MAX_FILE_MB}MB."},
                status_code=413
            )

        try:
            img = Image.open(io.BytesIO(content)).convert("RGBA")
        except Exception:
            return JSONResponse({"error": "Invalid image file"}, status_code=400)

        # Remove background
        output = remove(img)

        # If background color is provided, replace transparent background with color
        if bg_color:
            # Parse hex color (e.g., "#ffffff" -> (255, 255, 255))
            bg_color = bg_color.lstrip('#')
            r = int(bg_color[0:2], 16)
            g = int(bg_color[2:4], 16)
            b = int(bg_color[4:6], 16)
            
            # Create a new image with the specified background color
            background = Image.new('RGBA', output.size, (r, g, b, 255))
            # Composite the output on top of the colored background
            output = Image.alpha_composite(background, output)

        buf = io.BytesIO()
        output.save(buf, format="PNG")
        buf.seek(0)

        return Response(content=buf.getvalue(), media_type="image/png")

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

@app.post("/convert")
async def convert_image(file: UploadFile = File(...), target_format: str = Form(...)):
    try:
        content = await file.read()
        
        # Open image
        try:
            image = Image.open(io.BytesIO(content))
        except Exception:
            # Try specific handlers for HEIC/SVG if PIL fails
            # Note: Production would need robust content-type checking
            return JSONResponse({"error": "Unsupported or invalid image format"}, status_code=400)

        # Handle RGBA to RGB conversion for JPG (which doesn't support alpha)
        if target_format.lower() in ['jpg', 'jpeg'] and image.mode in ('RGBA', 'LA'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[-1])
            image = background
        elif target_format.lower() in ['jpg', 'jpeg'] and image.mode != 'RGB':
            image = image.convert('RGB')

        # Save to buffer
        buf = io.BytesIO()
        
        # Map format strings to PIL format names
        format_map = {
            'jpg': 'JPEG',
            'jpeg': 'JPEG',
            'png': 'PNG',
            'webp': 'WEBP',
            'gif': 'GIF',
            'ico': 'ICO'
        }
        
        pil_format = format_map.get(target_format.lower())
        if not pil_format:
            return JSONResponse({"error": f"Target format {target_format} not supported"}, status_code=400)

        image.save(buf, format=pil_format)
        buf.seek(0)

        # Determine media type
        media_types = {
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'webp': 'image/webp'
        }
        
        return Response(content=buf.getvalue(), media_type=media_types.get(target_format.lower(), 'application/octet-stream'))

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"

def safe_shared_path(filename: str) -> str:
    filename = os.path.basename(filename)
    return os.path.join("static", "shared", filename)

@app.get("/download/{filename}")
async def download_shared(filename: str):
    filepath = safe_shared_path(filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        filepath,
        media_type="image/png",
        filename="background_removed.png",
        headers={"Cache-Control": "no-store"},
    )

@app.get("/m/{filename}")
async def mobile_landing(filename: str):
    filename = os.path.basename(filename)
    filepath = safe_shared_path(filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")

    display_url = f"/static/shared/{filename}"
    download_url = f"/download/{filename}"

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Your Image is Ready</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      margin: 0;
      padding: 20px;
      background-color: #f5f5f7;
      color: #1d1d1f;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify_content: center;
      min-height: 100vh;
      text-align: center;
    }}
    .container {{
      background: white;
      padding: 30px;
      border-radius: 20px;
      box-shadow: 0 4px 6px rgba(0,0,0,0.1);
      max-width: 90%;
      width: 400px;
    }}
    h2 {{
      margin-top: 0;
      font-weight: 600;
      font-size: 24px;
    }}
    p {{
      color: #86868b;
      margin-bottom: 20px;
    }}
    img {{
      max-width: 100%;
      height: auto;
      border-radius: 12px;
      margin-bottom: 20px;
      border: 1px solid #e5e5e5;
      background-color: #f0f0f0; /* Checkerboard pattern could go here */
      background-image: linear-gradient(45deg, #ccc 25%, transparent 25%), linear-gradient(-45deg, #ccc 25%, transparent 25%), linear-gradient(45deg, transparent 75%, #ccc 75%), linear-gradient(-45deg, transparent 75%, #ccc 75%);
      background-size: 20px 20px;
      background-position: 0 0, 0 10px, 10px -10px, -10px 0px;
    }}
    .btn {{
      display: inline-block;
      padding: 16px 24px;
      background-color: #0071e3;
      color: white;
      text-decoration: none;
      border-radius: 980px; /* Pill shape */
      font-weight: 500;
      font-size: 17px;
      transition: all 0.2s ease;
      box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }}
    .btn:active {{
      transform: scale(0.98);
      background-color: #0077ed;
    }}
    .hint {{
      margin-top: 15px;
      font-size: 13px;
      color: #86868b;
    }}
  </style>
</head>
<body>
  <div class="container">
    <h2>Your PNG is ready!</h2>
    <p>Here is your background-removed image.</p>
    
    <img src="{display_url}" alt="Processed Image" />
    
    <a href="{download_url}" download="background_removed.png" class="btn">
      Download Image
    </a>
    
    <div class="hint">
      Tip: If the button doesn't work, tap and hold the image to "Save to Photos".
    </div>
  </div>
</body>
</html>"""
    return HTMLResponse(content=html, headers={"Cache-Control": "no-store"})

@app.post("/share-mobile")
async def share_mobile(file: UploadFile = File(...)):
    try:
        content = await file.read()
        
        # Save file with unique ID
        file_id = str(uuid.uuid4())
        
        # Determine extension from uploaded file
        original_filename = file.filename if file.filename else "image.png"
        _, ext = os.path.splitext(original_filename)
        if not ext:
            ext = ".png"
        filename = f"{file_id}{ext}"
        filepath = os.path.join("static", "shared", filename)
        
        with open(filepath, "wb") as f:
            f.write(content)
            
        # Generate URL
        local_ip = get_local_ip()
        url = f"http://{local_ip}:8000/m/{filename}"
        download_url = f"http://{local_ip}:8000/download/{filename}"
        
        # Generate QR Code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=6,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)
        
        img_qr = qr.make_image(fill_color="black", back_color="white")
        
        # Convert QR to base64
        buf = io.BytesIO()
        img_qr.save(buf, format="PNG")
        qr_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        
        return JSONResponse({
            "url": url,
            "download_url": download_url,
            "qr_code": f"data:image/png;base64,{qr_base64}"
        })

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
