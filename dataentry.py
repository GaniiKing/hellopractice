import time
import json
import pandas as pd
import pyautogui
import pytesseract
from PIL import Image
import mss
import ollama
import os
import re
import winsound  # for playing beep sounds

# ================= CONFIG =================
EXCEL_FILE = "data.xlsx"
MODEL_NAME = "llava-llama3"
SCREENSHOT_REGION = None  # None = full screen, or dict: {"top":100,"left":200,"width":800,"height":1000}
SUBMIT_BUTTON_IMAGE = "submit_button.png"  # optional screenshot of submit button
WAIT_AFTER_SUBMIT = 2  # seconds
START_DELAY = 3  # seconds delay before starting
# ==========================================



# Load Excel
df = pd.read_excel(EXCEL_FILE)

# Map field labels to Excel columns
LABEL_MAP = {
    "Name": "name",
    "Email": "email",
    "Address": "address",
    "Phone number": "phone",
    "Comments": "comments"
}

# ---------------- Helper Functions ----------------

def play_sound(frequency=1000, duration=200):
    """Play a beep sound"""
    winsound.Beep(frequency, duration)

def capture_screen(region=None):
    """Capture a screenshot"""
    with mss.mss() as sct:
        monitor = region if region else sct.monitors[1]
        sct_img = sct.grab(monitor)
        img = Image.frombytes("RGB", sct_img.size, sct_img.rgb)
        play_sound(800, 150)  # sound for screenshot taken
        return img

def parse_llm_response(llm_response):
    """Extract JSON array from LLM response safely"""
    match = re.search(r'\[.*\]', llm_response, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError as e:
            print("❌ JSON decode error:", e)
            return []
    else:
        print("❌ Could not find JSON array in LLM response")
        return []

def ask_llm(image, excel_data):
    """Ask LLaVA-LLaMA3 for field coordinates"""
    # Save temporary screenshot
    temp_path = "temp_screenshot.png"
    image.save(temp_path)

    prompt = f"""
You are a form-filling assistant.
The user has the following data: {excel_data}

The screenshot of the form is provided as image input.
Detect all input fields (text boxes, textareas) with their labels,
and provide the coordinates (x, y) to click and what value to type.

Respond ONLY in JSON array format like:
[
  {{"label":"Name", "x":100, "y":200,"value":"John Doe"}},
  ...
]
"""
    response = ollama.chat(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt,
        "images":[temp_path]}]
    )

    os.remove(temp_path)  # cleanup
    return response["message"]["content"]

def move_and_type(x, y, text):
    """Move mouse, click, and type"""
    pyautogui.click(x, y)
    pyautogui.write(text, interval=0.05)

def click_submit():
    """Click submit button (image or predefined coordinates)"""
    try:
        # Option 1: image matching
        if os.path.exists(SUBMIT_BUTTON_IMAGE):
            btn = pyautogui.locateCenterOnScreen(SUBMIT_BUTTON_IMAGE, confidence=0.8)
            if btn:
                pyautogui.click(btn)
                play_sound(1200, 250)  # sound for submission
                return True

        # Option 2: manual coordinates (change to your screen)
        # pyautogui.click(1000, 800)
        # play_sound(1200, 250)
        # return True

        print("⚠️ Submit button not found")
        return False
    except:
        print("❌ Error clicking submit")
        return False

# ---------------- Main Loop ----------------

print(f"⏳ Waiting {START_DELAY} seconds before starting...")
time.sleep(START_DELAY)

for index, row in df.iterrows():
    print(f"\n🔹 Processing row {index + 1}")

    # Capture screen
    screenshot = capture_screen(SCREENSHOT_REGION)

    # Ask LLM for field coordinates
    excel_data = row.to_dict()
    llm_response = ask_llm(screenshot, excel_data)
    print("LLM response:", llm_response)

    instructions = parse_llm_response(llm_response)

    # Fill fields
    for instr in instructions:
        label = instr.get("label", "")
        excel_col = LABEL_MAP.get(label)
        if excel_col:
            instr["value"] = str(excel_data.get(excel_col, ""))
            move_and_type(instr["x"], instr["y"], instr["value"])
            time.sleep(0.5)

    # Click submit
    if click_submit():
        print("✅ Form submitted!")
    else:
        print("⚠️ Could not submit form")

    time.sleep(WAIT_AFTER_SUBMIT)

    # Reload form for next row
    print("🔄 Reload form for next row")
    pyautogui.hotkey('ctrl', 'r')  # refresh browser tab
    time.sleep(2)
