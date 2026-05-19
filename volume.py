
import os
import cv2 as cv
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import torch
import torch.nn as nn
import collections
from collections import Counter
import time


from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

device = AudioUtilities.GetSpeakers()
volume = device.EndpointVolume.QueryInterface(IAudioEndpointVolume)
volume.SetMasterVolumeLevelScalar(0.5, None) 


os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

def main():

    # mediapipe
    # TODO, UPDATE SOLUTIONS TO TASKS 
    mp_hands = mp.solutions.hands
    mp_draw  = mp.solutions.drawing_utils
    mp_style = mp.solutions.drawing_styles

    hands    = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6
    )

    devices = AudioUtilities.GetSpeakers()
    volume = device.EndpointVolume.QueryInterface(IAudioEndpointVolume)


    show_skeleton  = True
    fps_times      = collections.deque(maxlen=30)

    cap = cv.VideoCapture(0)

    while cap.isOpened():
        ok, frame = cap.read()
        if not ok:
            break

        img = cv.flip(frame, 1)
        #img_rgb = cv.cvtColor(img, cv.COLOR_BGR2RGB)
        results = hands.process(img)

        if results.multi_hand_landmarks:
            lms = results.multi_hand_landmarks[0]

            # draw skeleton
            if show_skeleton:
                mp_draw.draw_landmarks(
                    img, lms, mp_hands.HAND_CONNECTIONS,
                    mp_style.get_default_hand_landmarks_style(),
                    mp_style.get_default_hand_connections_style()
                )

        key = cv.waitKey(1) & 0xFF

        if   key == ord('q'): break
        elif key == ord('s'): show_skeleton  = not show_skeleton

        try:
            if lms.landmark[8].y is not None:
                distance = dist = np.sqrt(np.sum((lms.landmark[8].y - lms.landmark[4].y)**2))
                normalized_volume = distance /0.5
                volume.SetMasterVolumeLevelScalar(normalized_volume, None)  # Set volume based on
                print(f"Normalized Volume: {normalized_volume}")
        except Exception as e:
            print(f"did not find hand landmarks")

    

    cv.imshow('Hand Gesture Recognition', img)
    cap.release()
    cv.destroyAllWindows()


if __name__ == "__main__":
    main()