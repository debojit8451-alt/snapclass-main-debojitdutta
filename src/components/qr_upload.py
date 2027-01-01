import streamlit as st
import cv2
import numpy as np

from PIL import Image
from urllib.parse import urlsplit, parse_qs
from uuid import UUID


def qr_upload_section():

    with st.expander("Upload QR Code"):

        st.info(
            "Upload the invitation QR code shared by your teacher."
        )

        qr_file = st.file_uploader(
            "Upload QR Code",
            type=["png", "jpg", "jpeg", "webp"],
            key="subject_qr_upload"
        )

        if st.button(
            "Scan & Enroll",
            type="primary",
            icon=":material/qr_code_scanner:",
            width="stretch",
            disabled=qr_file is None
        ):

            try:

                if qr_file.size > 5 * 1024 * 1024:

                    st.error("Please upload an image smaller than 5 MB.")
                    return

                

                image = Image.open(qr_file)

                if image.width * image.height > 20_000_000:

                    st.error("Image resolution is too large.")
                    return

                image = np.array(image.convert("L"))

                

                detector = cv2.QRCodeDetector()

                decoded_data, points, _ = detector.detectAndDecode(
                    image
                )

                if not decoded_data:

                    st.error(
                        "QR code not detected. Please upload a clear image."
                    )

                    return

                # Validate invitation URL

                parsed_url = urlsplit(decoded_data)

                if (
                    parsed_url.scheme != "https"
                    or parsed_url.netloc.lower()
                    != "snap-attendance-main.streamlit.app"
                ):

                    st.error("Invalid Snap Class AI QR code.")
                    return

                params = parse_qs(parsed_url.query)

                tokens = params.get("invite", [])

                if len(tokens) != 1:

                    st.error("Invalid subject invitation QR code.")
                    return

                invite_token = str(UUID(tokens[0]))

            except Exception:

                st.error("Unable to process this QR code.")
                return

            

            st.query_params["invite"] = invite_token

            st.rerun()