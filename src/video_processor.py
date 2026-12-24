"""
src/video_processor.py
WebRTC video frame callback that feeds frames into VisionAnalyzer.
"""

from __future__ import annotations

import av
import cv2
import numpy as np
import streamlit as st
from streamlit_webrtc import VideoProcessorBase

from src.vision_analyzer import VisionAnalyzer


class InterviewVideoProcessor(VideoProcessorBase):
    """Receives webcam frames, draws feedback overlay, accumulates metrics."""

    def __init__(self):
        self.analyzer = VisionAnalyzer()
        self.last = {"face": False, "eye_contact": False,
                     "good_posture": False, "centered": False}

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        metrics = self.analyzer.process_frame(rgb)
        self.last = metrics

        # Overlay
        color_map = {
            "face": ((0, 200, 0), "Face: OK") ,
        }
        h, w = img.shape[:2]

        def put(text, y, ok):
            c = (0, 200, 0) if ok else (0, 0, 220)
            cv2.putText(img, text, (20, y), cv2.FONT_HERSHEY_SIMPLEX,
                        0.65, c, 2, cv2.LINE_AA)

        put(f"Face: {'YES' if metrics['face'] else 'NO'}", 40, metrics["face"])
        put(f"Eye contact: {'YES' if metrics['eye_contact'] else 'NO'}", 75, metrics["eye_contact"])
        put(f"Posture: {'GOOD' if metrics['good_posture'] else 'FIX'}", 110, metrics["good_posture"])
        put(f"Centered: {'YES' if metrics['centered'] else 'NO'}", 145, metrics["centered"])

        return av.VideoFrame.from_ndarray(img, format="bgr24")