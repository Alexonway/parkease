import os
import subprocess
import time

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUTPUT_DIR = r"C:\Users\Admin\.gemini\antigravity\scratch\parkease\report_screenshots"
os.makedirs(OUTPUT_DIR, exist_ok=True)

urls = [
    ("01_homepage.png", "http://127.0.0.1:8000/"),
    ("02_facilities.png", "http://127.0.0.1:8000/parking/"),
    ("03_facility_grid.png", "http://127.0.0.1:8000/parking/aiims-new-delhi-parking/"),
    ("04_emergency_checkout.png", "http://127.0.0.1:8000/book/?slot_id=74&is_emergency=1"),
    ("05_digital_pass.png", "http://127.0.0.1:8000/booking/PK-EMERG9/"),
    ("06_penalty_settlement.png", "http://127.0.0.1:8000/booking/PK-EMERG9/pay-penalty/"),
    ("07_gate_scanner.png", "http://127.0.0.1:8000/verify-ticket/PK-EMERG9/"),
]

for filename, url in urls:
    out_file = os.path.join(OUTPUT_DIR, filename)
    cmd = [
        EDGE_PATH,
        "--headless=new",
        "--disable-gpu",
        "--window-size=1280,820",
        f"--screenshot={out_file}",
        url
    ]
    print(f"Capturing {filename} from {url}...")
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if os.path.exists(out_file):
        print(f"Saved {filename} ({os.path.getsize(out_file)} bytes)")
    else:
        print(f"Failed {filename}")

print("All base screenshots captured successfully!")
