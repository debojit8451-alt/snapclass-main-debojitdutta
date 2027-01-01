import streamlit as st
import numpy as np
import time

from PIL import Image

from src.UI.base_layout import (
    style_background_dashboard,
    style_base_layout
)

from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.components.subject_card import subject_card

from src.pipelines.face_pipeline import (
    predict_attendance,
    get_face_embedding,
    train_classifier
)

from src.pipelines.voice_pipeline import get_voice_embedding

from src.database.db import (
    get_all_students,
    create_student,
    get_student_subjects,
    get_student_attendance,
    unenroll_student_to_subject
)

from src.components.qr_upload import qr_upload_section


# ==========================================
# STUDENT DASHBOARD
# ==========================================

def student_dashboard():

    student_data = st.session_state.student_data
    student_id = student_data['student_id']

    c1, c2 = st.columns(
        2,
        vertical_alignment='center',
        gap='xxlarge'
    )

    with c1:
        header_dashboard()

    with c2:

        st.subheader(f"Welcome, {student_data['name']}")

        if st.button(
            "Logout",
            type='secondary',
            key='loginbackbtn'
        ):
            st.session_state['is_logged_in'] = False

            del st.session_state.student_data

            st.query_params.clear()

            st.rerun()

    st.space()

    # Enrolled subjects heading

    c1, c2 = st.columns(2)

    with c1:

        st.markdown(
            """<h2 class="dashboard-heading">
            Your Enrolled Subjects
            </h2>""",
            unsafe_allow_html=True
        )

    with c2:
        with st.container(key="qr_panel"):
            qr_upload_section()

    st.divider()

    # Fetch subjects and attendance records

    with st.spinner('Loading your enrolled subjects...'):

        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}

    # Calculate attendance statistics

    for log in logs:

        sid = log['subject_id']

        if sid not in stats_map:

            stats_map[sid] = {
                "total": 0,
                "attended": 0
            }

        stats_map[sid]['total'] += 1

        if log.get('is_present'):

            stats_map[sid]['attended'] += 1

    # Display enrolled subjects

    cols = st.columns(2)

    for i, sub_node in enumerate(subjects):

        sub = sub_node['subjects']
        sid = sub['subject_id']

        stats = stats_map.get(
            sid,
            {
                "total": 0,
                "attended": 0
            }
        )

        # Unenroll from subject

        def unenroll_button(
            subject_id=sid,
            subject_name=sub['name']
        ):

            if st.button(
                "Unenroll from this course",
                type='tertiary',
                width='stretch',
                icon=':material/delete_forever:',
                key=f"unenroll_{subject_id}"
            ):

                unenroll_student_to_subject(
                    student_id,
                    subject_id
                )

                st.toast(
                    f"Unenrolled from {subject_name} successfully!"
                )

                st.rerun()

        with cols[i % 2]:

            subject_card(
                name=sub['name'],
                code=sub['subject_code'],
                section=sub['section'],

                stats=[
                    ('📅', 'Total', stats['total']),
                    ('✅', 'Attended', stats['attended']),
                ],

                footer_callback=unenroll_button
            )

    footer_dashboard()


# ==========================================
# STUDENT LOGIN AND REGISTRATION
# ==========================================

def student_screen():

    style_background_dashboard()
    style_base_layout()

    # Open dashboard if student is logged in

    if "student_data" in st.session_state:

        student_dashboard()
        return

    # Header section

    c1, c2 = st.columns(
        2,
        vertical_alignment='center',
        gap='xxlarge'
    )

    with c1:
        header_dashboard()

    with c2:

        if st.button(
            "Go back to Home",
            type='secondary',
            key='loginbackbtn',
            shortcut="control+backspace"
        ):

            st.session_state['login_type'] = None

            st.query_params.clear()

            st.rerun()

    # FaceID login

    st.header(
        'Login using FaceID',
        text_alignment='center'
    )

    if st.query_params.get("invite"):

        st.info(
            "Log in or register to accept your subject invitation."
        )

    st.space()
    st.space()

    show_registration = False

    photo_source = st.camera_input(
        "Position your face in the center"
    )

    # ==========================================
    # FACE RECOGNITION
    # ==========================================

    if photo_source:

        img = np.array(
            Image.open(photo_source).convert("RGB")
        )

        with st.spinner('AI is scanning...'):

            detected, all_ids, num_faces = predict_attendance(img)

            if num_faces == 0:

                st.warning('Face not found!')

            elif num_faces > 1:

                st.warning('Multiple faces found!')

            else:

                if detected:

                    student_id = list(detected.keys())[0]

                    all_students = get_all_students()

                    student = next(
                        (
                            s for s in all_students
                            if s['student_id'] == student_id
                        ),
                        None
                    )

                    if student:

                        st.session_state.is_logged_in = True
                        st.session_state.user_role = 'student'
                        st.session_state.student_data = student

                        st.toast(
                            f"Welcome Back {student['name']}!"
                        )

                        time.sleep(1)

                        st.rerun()

                else:

                    st.info(
                        'Face not recognized! '
                        'You might be a new student!'
                    )

                    show_registration = True

    # ==========================================
    # NEW STUDENT REGISTRATION
    # ==========================================

    if show_registration:

        with st.container(border=True):

            st.header('Register New Profile')

            new_name = st.text_input(
                "Enter your name",
                placeholder='E.g. Debojit Dutta'
            )

            # ==========================================
            # OPTIONAL VOICE ENROLLMENT
            # ==========================================

            st.subheader('Optional: Voice Enrollment')

            st.info(
                "Enroll your voice for voice-based attendance."
            )

            audio_data = None

            try:

                audio_data = st.audio_input(
                    'Record a short phrase such as: '
                    'I am present. My name is Debojit.'
                )

            except Exception:

                st.error('Audio recording failed!')

            # ==========================================
            # CREATE STUDENT ACCOUNT
            # ==========================================

            if st.button(
                'Create Account',
                type='primary'
            ):

                if new_name.strip():

                    with st.spinner('Creating profile...'):

                        img = np.array(
                            Image.open(photo_source).convert("RGB")
                        )

                        encodings = get_face_embedding(img)

                        if (
                            encodings is not None
                            and len(encodings) == 1
                        ):

                            # Generate face embedding

                            face_emb = np.asarray(
                                encodings[0]
                            ).tolist()

                            # Voice enrollment is optional

                            voice_emb = None

                            if audio_data:

                                voice_emb = get_voice_embedding(
                                    audio_data.getvalue()
                                )

                                if voice_emb is None:

                                    st.error(
                                        "Voice enrollment failed. "
                                        "Please record again."
                                    )

                                    return

                            # Save student to Supabase

                            response_data = create_student(
                                new_name.strip(),
                                face_embedding=face_emb,
                                voice_embedding=voice_emb
                            )

                            if response_data:

                                # Retrain face classifier

                                train_classifier()

                                # Initialize login session

                                st.session_state.is_logged_in = True
                                st.session_state.user_role = 'student'

                                st.session_state.student_data = (
                                    response_data[0]
                                )

                                st.toast(
                                    f"Profile Created! Hi {new_name}!"
                                )

                                time.sleep(1)

                                st.rerun()

                            else:

                                st.error(
                                    "Account creation failed!"
                                )

                        else:

                            st.error(
                                "Please capture a clear image "
                                "containing exactly one face."
                            )

                else:

                    st.warning(
                        'Please enter your name!'
                    )

    footer_dashboard()
