import cv2
import mediapipe as mp
import requests
import os


BUFFER_DIR = "buffer"
TEXT_FILE = "buffer/text.txt"  # file containing the text to send
SOURCE_FOLDER = "files_to_send"  # folder containing files to copy
DOWNLOAD_DIR = "downloaded"  # folder to save downloaded files


# Ensure required directories exist
os.makedirs(BUFFER_DIR, exist_ok=True)
os.makedirs(SOURCE_FOLDER, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
last_sent_text = ""

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils


cap = cv2.VideoCapture(0)

SERVER_URL = "http://127.0.0.1:5000"
prev_gesture = None

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)
    gesture = "No hand"

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw skeleton dots and connections
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Gesture detection: simple open/closed fist
            tips_ids = [4, 8, 12, 16, 20]
            folded = 0
            for tip_id in tips_ids[1:]:  # skip thumb for simplicity
                tip = hand_landmarks.landmark[tip_id]
                pip = hand_landmarks.landmark[tip_id - 2]
                if tip.y > pip.y:
                    folded += 1
            if folded >= 3:
                gesture = "Fist"
            else:
                gesture = "Open Hand"

    # Send HTTP requests on gesture transitions
    if gesture != prev_gesture:

        if gesture == "Fist":
            # Instead of moving files, POST the random text to the server
            try:
                random_text = """Random line 1\nRandom line 2\nRandom line 3\nRandom line 4\nRandom line 5\nRandom line 6\nRandom line 7\nRandom line 8\nRandom line 9\nRandom line 10"""
                resp = requests.post(f"{SERVER_URL}/api/random_text", json={"text": random_text})
                resp.raise_for_status()
                requests.post(f"{SERVER_URL}/api/files_copied")
                print("[INFO] Fist detected: random text posted & /api/files_copied triggered")
            except Exception as e:
                print(f"[ERROR] Could not post random text or notify server (fist): {e}")
        elif gesture == "Open Hand" and prev_gesture == "Fist":
            try:
                requests.post(f"{SERVER_URL}/api/files_ready")
                print("[INFO] Fist released: /api/files_ready triggered")
            except Exception as e:
                print(f"[ERROR] Could not notify server (open hand): {e}")
        prev_gesture = gesture

    # Display gesture state
    cv2.putText(frame, f"Gesture: {gesture}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Gesture", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
