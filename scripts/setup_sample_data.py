#!/usr/bin/env python3
"""
Setup script: generates a sample medical PDF and uploads it to the
running local backend so you can immediately test the RAG system.

Usage (from project root, with both servers running via ./run_local.sh):
    source backend/venv/bin/activate
    python scripts/setup_sample_data.py
"""
import sys
import time
from pathlib import Path

# ── 1. Generate sample PDF ────────────────────────────────────────────────────
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

SAMPLES_DIR = Path(__file__).parent / "samples"
SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
pdf_path = SAMPLES_DIR / "sample_medical.pdf"

c = canvas.Canvas(str(pdf_path), pagesize=letter)
c.setFont("Helvetica-Bold", 16)
c.drawString(72, 750, "Medical Discharge Summary")
c.setFont("Helvetica", 11)

lines = [
    "Patient: John Doe   |   DOB: 1979-03-14   |   Age: 45",
    "Admission: 2024-11-01    Discharge: 2024-11-08",
    "",
    "PRIMARY DIAGNOSIS",
    "Acute bronchitis with secondary upper respiratory tract infection.",
    "",
    "CLINICAL COURSE",
    "Patient presented to ER with 5-day history of productive cough,",
    "low-grade fever (38.1 C), and mild dyspnea on exertion.",
    "Chest X-ray showed no consolidation or pneumonia.",
    "Sputum culture: negative for bacterial growth.",
    "Spirometry: mild obstructive pattern, FEV1/FVC = 0.68.",
    "",
    "TREATMENT GIVEN",
    "- IV fluids 1000 mL NaCl 0.9% over first 24 hours (dehydration).",
    "- Supplemental oxygen 2 L/min via nasal cannula for 48 hours.",
    "- Nebulized Albuterol (Salbutamol) 2.5 mg every 4 hours.",
    "- Oral Azithromycin 500 mg on Day 1, then 250 mg Days 2-5.",
    "- Paracetamol 500 mg PRN for fever (max 4g/day).",
    "",
    "DISCHARGE MEDICATIONS",
    "1. Azithromycin 250 mg PO once daily for 4 more days.",
    "2. Albuterol inhaler 2 puffs every 4-6 hours as needed.",
    "3. Guaifenesin 400 mg PO twice daily for 7 days (expectorant).",
    "4. Paracetamol 500 mg PRN if fever returns.",
    "",
    "ALLERGIES: No known drug allergies.",
    "",
    "FOLLOW-UP INSTRUCTIONS",
    "- Pulmonology follow-up in 2 weeks.",
    "- Repeat spirometry if symptoms persist beyond 3 weeks.",
    "- Return to ER if dyspnea worsens or fever > 39 C.",
    "",
    "Attending: Dr. Sarah Mitchell, MD — Internal Medicine / Pulmonology",
]

y = 720
for line in lines:
    if y < 72:
        c.showPage()
        c.setFont("Helvetica", 11)
        y = 750
    c.drawString(72, y, line)
    y -= 16

c.save()
print(f"✅ Sample PDF created: {pdf_path}")

# ── 2. Upload to local backend ────────────────────────────────────────────────
import urllib.request
import urllib.error

BACKEND_URL = "http://localhost:8000"

# Wait for backend to be ready
print("⏳ Waiting for backend to be ready...")
for attempt in range(10):
    try:
        with urllib.request.urlopen(f"{BACKEND_URL}/health", timeout=3) as r:
            if r.status == 200:
                print("✅ Backend is up")
                break
    except Exception:
        time.sleep(2)
else:
    print("❌ Backend not reachable at http://localhost:8000")
    print("   Start it first with: ./run_local.sh")
    sys.exit(1)

# Upload the PDF via multipart form
import urllib.request
import mimetypes

boundary = "----FormBoundary7MA4YWxkTrZu0gW"
pdf_bytes = pdf_path.read_bytes()
filename = pdf_path.name

body = (
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
    f"Content-Type: application/pdf\r\n\r\n"
).encode() + pdf_bytes + f"\r\n--{boundary}--\r\n".encode()

req = urllib.request.Request(
    f"{BACKEND_URL}/upload",
    data=body,
    method="POST",
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
)

print(f"⏳ Uploading and processing '{filename}' (this may take 30-60s for embedding)...")
try:
    with urllib.request.urlopen(req, timeout=120) as resp:
        import json
        result = json.loads(resp.read())
        print(f"✅ Upload complete!")
        print(f"   Document ID : {result.get('document_id')}")
        print(f"   Pages       : {result.get('page_count')}")
        print(f"   Chunks      : {result.get('chunks_created')}")
        print(f"\n🎉 Done! Open http://localhost:3000 and start asking questions.")
except urllib.error.HTTPError as e:
    body = e.read().decode()
    print(f"❌ Upload failed ({e.code}): {body}")
    sys.exit(1)
except urllib.error.URLError as e:
    print(f"❌ Connection error: {e.reason}")
    sys.exit(1)
