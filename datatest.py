import pynput
from pynput import mouse, keyboard
import json
import time
import pyautogui
import pandas as pd

# ================= CONFIG =================
EXCEL_FILE = "data.xlsx"            # Excel with your real data
RECORD_FILE = "form_demo.json"      # Stores recorded clicks + typed values
START_DELAY = 3
FIELD_DELAY = 0.3
SCREEN_HEIGHT = pyautogui.size().height
SCROLL_STEP = -300
# ==========================================

recorded_actions = []
current_field = None
typing_buffer = ""

# ---------------- Mouse Listener ----------------
def on_click(x, y, button, pressed):
    global current_field, typing_buffer
    if pressed:
        # Save previous field if typing_buffer has value
        if current_field is not None:
            current_field['value'] = typing_buffer
            recorded_actions.append(current_field)
        # Start new field
        current_field = {'x': x, 'y': y, 'value': ""}
        typing_buffer = ""
        print(f"Clicked at ({x},{y})")

# ---------------- Keyboard Listener ----------------
def on_press(key):
    global typing_buffer
    try:
        if hasattr(key, 'char') and key.char is not None:
            typing_buffer += key.char
        elif key == keyboard.Key.space:
            typing_buffer += ' '
        elif key == keyboard.Key.backspace:
            typing_buffer = typing_buffer[:-1]
    except:
        pass

# ---------------- Record Demo ----------------
def record_demo(duration=30):
    """
    Automatically records clicks and typed values for 'duration' seconds.
    """
    print(f"⏳ You have {START_DELAY} seconds to switch to the form...")
    time.sleep(START_DELAY)
    print(f"🖱️ Start filling the form normally. Recording for {duration} seconds...")

    with mouse.Listener(on_click=on_click) as mouse_listener, \
         keyboard.Listener(on_press=on_press) as key_listener:
        time.sleep(duration)  # record for fixed duration
        # Save last field
        global current_field, typing_buffer
        if current_field is not None:
            current_field['value'] = typing_buffer
            recorded_actions.append(current_field)

    # Save recorded actions
    with open(RECORD_FILE, 'w') as f:
        json.dump(recorded_actions, f, indent=2)
    print(f"✅ Demo recorded in {RECORD_FILE}")

# ---------------- Replay Actions ----------------
def replay_actions():
    df = pd.read_excel(EXCEL_FILE)
    with open(RECORD_FILE, 'r') as f:
        actions = json.load(f)

    print(f"⏳ Waiting {START_DELAY} seconds before replaying...")
    time.sleep(START_DELAY)

    for index, row in df.iterrows():
        print(f"\n🔹 Replaying row {index + 1}")
        for i, act in enumerate(actions):
            x, y = act["x"], act["y"]
            # Scroll if field is off-screen
            while y > SCREEN_HEIGHT - 50:
                pyautogui.scroll(SCROLL_STEP)
                time.sleep(0.3)
                y -= abs(SCROLL_STEP)
            pyautogui.click(x, y)
            # Type Excel value instead of demo value
            if i < len(df.columns):
                val = str(row[df.columns[i]])
                pyautogui.write(val, interval=0.05)
            time.sleep(FIELD_DELAY)
        # Reload form for next row
        pyautogui.hotkey('ctrl', 'r')
        time.sleep(2)
        print("✅ Row replayed.")

# ---------------- Main ----------------
if __name__ == "__main__":
    mode = input("Select mode: (r)ecord demo or (p)lay Excel? [r/p]: ").lower()
    if mode == 'r':
        duration = int(input("Enter demo recording duration in seconds: "))
        record_demo(duration)
    elif mode == 'p':
        replay_actions()
    else:
        print("Invalid mode. Exiting.")
