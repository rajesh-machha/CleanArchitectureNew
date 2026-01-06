import cv2
import mediapipe as mp
import numpy as np
import os

def overlay_image(background, overlay, position):
    """Overlay one image on top of another at a given position."""
    x, y = position
    h, w, _ = overlay.shape

    # Ensure the overlay has an alpha channel; if not, create one
    if overlay.shape[2] == 3:  # No alpha channel
        alpha_overlay = np.ones((h, w), dtype=np.float32)
        overlay = np.dstack((overlay, (alpha_overlay * 255).astype(np.uint8)))

    alpha_overlay = overlay[:, :, 3] / 255.0
    alpha_background = 1.0 - alpha_overlay

    for c in range(3):
        background[y:y+h, x:x+w, c] = (
            alpha_overlay * overlay[:, :, c] +
            alpha_background * background[y:y+h, x:x+w, c]
        )
    return background

def load_hairstyle_images(folder_path):
    """Load hairstyle images with transparent backgrounds."""
    hairstyles = []
    for filename in os.listdir(folder_path):
        if filename.endswith(".png"):
            img = cv2.imread(os.path.join(folder_path, filename), cv2.IMREAD_UNCHANGED)
            if img is not None:
                if img.shape[2] == 3:  # Add alpha channel if missing
                    h, w, _ = img.shape
                    alpha_channel = np.ones((h, w), dtype=np.uint8) * 255
                    img = np.dstack((img, alpha_channel))
                hairstyles.append(img)
    return hairstyles

def main():
    try:
        # Verify if mediapipe is correctly installed
        mp_face_detection = mp.solutions.face_detection
        mp_drawing = mp.solutions.drawing_utils
    except ModuleNotFoundError as e:
        print("Error: Required module not found. Ensure that mediapipe is installed using 'pip install mediapipe'.")
        return

    # Load hairstyle images
    hairstyle_images = load_hairstyle_images("hairstyles")
    if not hairstyle_images:
        print("No hairstyle images found in the 'hairstyles' directory. Please add .png images.")
        return

    current_hairstyle = 0
    cap = cv2.VideoCapture(0)
    
    with mp_face_detection.FaceDetection(min_detection_confidence=0.5) as face_detection:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("Failed to capture frame from camera. Exiting.")
                break

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_detection.process(rgb_frame)

            if results.detections:
                for detection in results.detections:
                    bboxC = detection.location_data.relative_bounding_box
                    ih, iw, _ = frame.shape
                    x, y, w, h = int(bboxC.xmin * iw), int(bboxC.ymin * ih), int(bboxC.width * iw), int(bboxC.height * ih)

                    # Resize the current hairstyle to match the face width
                    if len(hairstyle_images) > 0:
                        hairstyle = hairstyle_images[current_hairstyle]
                        hairstyle_resized = cv2.resize(hairstyle, (w, int(h * 0.6)), interpolation=cv2.INTER_AREA)

                        # Overlay the hairstyle just above the head
                        y_offset = max(0, y - int(h * 0.6))
                        x_offset = max(0, x)

                        try:
                            frame = overlay_image(frame, hairstyle_resized, (x_offset, y_offset))
                        except Exception as e:
                            print(f"Error overlaying image: {e}")

            cv2.imshow('Hairstyle Matcher', frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('n'):
                current_hairstyle = (current_hairstyle + 1) % len(hairstyle_images)

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
