
import streamlit as st
import av
import cv2

from streamlit_webrtc import webrtc_streamer, VideoProcessorBase

st.set_page_config(page_title="WebRTC Connection Test")
st.title("WebRTC Connection Test")


class TestProcessor(VideoProcessorBase):

    def __init__(self):
        print("TEST: Processor initialized")
        self.count = 0

    def recv(self, frame):

        self.count += 1

        if self.count == 1:
            print("TEST: FIRST VIDEO FRAME RECEIVED")

        image = frame.to_ndarray(format="bgr24")

        cv2.putText(
            image,
            f"Frames received: {self.count}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )


ctx = webrtc_streamer(
    key="webrtc-stun-test",
    video_processor_factory=TestProcessor,
    media_stream_constraints={
        "video": True,
        "audio": False
    },
    rtc_configuration={
        "iceServers": [
            {
                "urls": [
                    "stun:stun.l.google.com:19302"
                ]
            }
        ]
    },
    async_processing=True
)

st.write("WebRTC playing:", ctx.state.playing)
st.write("WebRTC state:", ctx.state)
