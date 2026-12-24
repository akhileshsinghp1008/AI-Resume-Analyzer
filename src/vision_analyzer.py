"""
src/vision_analyzer.py
Real-time body-language analysis using MediaPipe FaceMesh + Pose.
"""

from __future__ import annotations

import cv2
import mediapipe as mp
import numpy as np


class VisionAnalyzer:
    """Analyzes frames for face presence, eye contact, and posture."""

    def __init__(self):
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.pose = mp.solutions.pose.Pose(
            min_detection_confidence=0.5, min_tracking_confidence=0.5
        )

        # Running counters
        self.frames_total = 0
        self.frames_face = 0
        self.frames_eye_contact = 0
        self.frames_good_posture = 0
        self.frames_centered = 0
        self.blink_counter = 0
        self._last_ear = 1.0

        # Landmark indices
        self.L_EYE = [33, 160, 158, 133, 153, 144]
        self.R_EYE = [362, 385, 387, 263, 373, 380]
        self.NOSE_TIP = 1

    # ------------------------------------------------------------------
    def _eye_aspect_ratio(self, landmarks, eye_idx, w, h):
        pts = [(landmarks[i].x * w, landmarks[i].y * h) for i in eye_idx]
        # vertical distances
        v1 = np.linalg.norm(np.array(pts[1]) - np.array(pts[5]))
        v2 = np.linalg.norm(np.array(pts[2]) - np.array(pts[4]))
        # horizontal
        horiz = np.linalg.norm(np.array(pts[0]) - np.array(pts[3]))
        return (v1 + v2) / (2.0 * horiz + 1e-6)

    # ------------------------------------------------------------------
    def process_frame(self, frame_rgb: np.ndarray) -> dict:
        """Analyze one RGB frame and return instantaneous metrics."""
        self.frames_total += 1
        h, w = frame_rgb.shape[:2]
        result = {"face": False, "eye_contact": False,
                  "good_posture": False, "centered": False}

        # ----- Face / eye contact -----
        fm = self.face_mesh.process(frame_rgb)
        if fm.multi_face_landmarks:
            result["face"] = True
            self.frames_face += 1
            lm = fm.multi_face_landmarks[0].landmark

            ear_l = self._eye_aspect_ratio(lm, self.L_EYE, w, h)
            ear_r = self._eye_aspect_ratio(lm, self.R_EYE, w, h)
            ear = (ear_l + ear_r) / 2.0

            # Blink detection (simple threshold)
            if ear < 0.20 and self._last_ear >= 0.20:
                self.blink_counter += 1
            self._last_ear = ear

            # Nose horizontally centered → looking forward
            nose_x = lm[self.NOSE_TIP].x
            if 0.35 < nose_x < 0.65:
                result["eye_contact"] = True
                self.frames_eye_contact += 1

            # Head centered in frame
            if 0.25 < nose_x < 0.75:
                result["centered"] = True
                self.frames_centered += 1

        # ----- Posture -----
        pr = self.pose.process(frame_rgb)
        if pr.pose_landmarks:
            lms = pr.pose_landmarks.landmark
            # 11 = left shoulder, 12 = right shoulder
            l_sh = lms[11]
            r_sh = lms[12]
            # Shoulders level and visible
            if abs(l_sh.y - r_sh.y) < 0.06 and l_sh.visibility > 0.5 and r_sh.visibility > 0.5:
                result["good_posture"] = True
                self.frames_good_posture += 1

        return result

    # ------------------------------------------------------------------
    def summary(self) -> dict:
        """Aggregate metrics at the end of the session."""
        t = max(self.frames_total, 1)
        return {
            "face_presence_pct": round(100 * self.frames_face / t, 1),
            "eye_contact_pct": round(100 * self.frames_eye_contact / t, 1),
            "good_posture_pct": round(100 * self.frames_good_posture / t, 1),
            "centered_pct": round(100 * self.frames_centered / t, 1),
            "blinks": self.blink_counter,
            "duration_sec_est": round(t / 30, 1),  # ~30 fps assumption
        }

    def reset(self):
        self.__init__()