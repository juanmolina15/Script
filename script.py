import cv2
import os
import numpy as np
import time
from tkinter import Tk
from tkinter.filedialog import askopenfilename

Tk().withdraw()

video_path = askopenfilename(
    title="Selecciona un video",
    filetypes=[("Videos", "*.mp4 *.avi *.mov")]
)

if not video_path:
    print("❌ No seleccionaste ningún video")
    exit()

output_folder = "frames_output"

seconds_between_frames = 1


os.makedirs(output_folder, exist_ok=True)


def enhance_frame(frame):


    lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)

    l, a, b = cv2.split(lab)

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    l = clahe.apply(l)

    lab = cv2.merge((l, a, b))

    enhanced = cv2.cvtColor(
        lab,
        cv2.COLOR_LAB2BGR
    )

    kernel = np.array([
        [0, -1, 0],
        [-1, 5, -1],
        [0, -1, 0]
    ], dtype=np.float32)

    sharpened = cv2.filter2D(
        enhanced,
        -1,
        kernel
    )

    return sharpened


cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("❌ Error al abrir el video")
    exit()

total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps = cap.get(cv2.CAP_PROP_FPS)

video_duration = total_frames / fps


frame_interval = int(fps * seconds_between_frames)

frame_id = 0
saved_id = 0

start_time = time.time()

print("\n⏳ Procesando video...\n")


while cap.isOpened():

    ret, frame = cap.read()

    if not ret:
        break

    if frame_id % frame_interval == 0:

        improved = enhance_frame(frame)


        filename = os.path.join(
            output_folder,
            f"frame_{saved_id:06d}.jpg"
        )

        cv2.imwrite(filename, improved)

        saved_id += 1

    frame_id += 1

    if frame_id % 30 == 0:

        progress = (frame_id / total_frames) * 100

        elapsed = time.time() - start_time

        estimated_total = (
            elapsed / frame_id
        ) * total_frames

        remaining = estimated_total - elapsed

        print(
            f"\r🎞 {progress:.2f}% | "
            f"📸 Frames guardados: {saved_id} | "
            f"⏱ Tiempo restante: {remaining:.1f} seg",
            end=""
        )

cap.release()
cv2.destroyAllWindows()

total_time = time.time() - start_time

print("\n\n✅ Procesamiento terminado")
print(f"📸 Total de frames guardados: {saved_id}")
print(f"🎥 Duración del video: {video_duration:.1f} segundos")
print(f"⏱ Tiempo total: {total_time:.1f} segundos")
print(f"📂 Carpeta de salida: {output_folder}")
