import streamlit as st
import pandas as pd

from datetime import datetime

from src.pipelines.voice_pipeline import process_bulk_audio
from src.database.config import supabase

from src.components.dialog_attendance_results import (
    show_attendance_result
)


@st.dialog("Voice Attendance")
def voice_attendance_dialog(selected_subject_id):

    st.write(
        "Record classroom audio of students saying "
        "'I am present' to identify them using AI."
    )

    

    if (
        st.session_state.get("voice_attendance_subject_id")
        != selected_subject_id
    ):

        st.session_state.voice_attendance_results = None

        st.session_state.voice_attendance_subject_id = (
            selected_subject_id
        )

    

    audio_data = st.audio_input(
        "Record classroom audio"
    )

    

    if st.button(
        "Analyze Audio",
        width="stretch",
        type="primary",
        disabled=audio_data is None,
        icon=":material/mic:"
    ):

        st.session_state.voice_attendance_results = None

        if audio_data is None:

            st.warning("Please record classroom audio first.")
            return

        audio_bytes = audio_data.getvalue()

        if not audio_bytes:

            st.warning("Audio recording is empty.")
            return

        with st.spinner("Processing audio data..."):

           

            enrolled_res = (
                supabase.table("subject_students")
                .select("*, students(*)")
                .eq("subject_id", selected_subject_id)
                .execute()
            )

            enrolled_students = enrolled_res.data

            if not enrolled_students:

                st.warning(
                    "No students enrolled in this course."
                )

                return

           

            candidates_dict = {
                s["students"]["student_id"]:
                s["students"]["voice_embedding"]

                for s in enrolled_students

                if s["students"].get("voice_embedding")
            }

            if not candidates_dict:

                st.error(
                    "No enrolled students have registered voice profiles."
                )

                return

          

            detected_scores = process_bulk_audio(
                audio_bytes,
                candidates_dict
            )

            if not detected_scores:

                st.warning(
                    "No student voices were recognized. "
                    "Please record clear classroom audio again."
                )

                return

           

            results = []
            attendance_to_log = []

            current_timestamp = datetime.now().strftime(
                "%Y-%m-%dT%H:%M:%S"
            )

            for node in enrolled_students:

                student = node["students"]
                student_id = student["student_id"]

                

                if student_id not in candidates_dict:

                    results.append({
                        "Name": student["name"],
                        "ID": student_id,
                        "Source": "-",
                        "Status": "⚠️ Voice not registered"
                    })

                    continue

                score = detected_scores.get(
                    student_id,
                    0.0
                )

                is_present = bool(score > 0)

                results.append({
                    "Name": student["name"],
                    "ID": student_id,
                    "Source": round(float(score), 3)
                    if is_present else "-",
                    "Status": "✅ Present"
                    if is_present else "❌ Absent"
                })

                attendance_to_log.append({
                    "student_id": student_id,
                    "subject_id": selected_subject_id,
                    "timestamp": current_timestamp,
                    "is_present": is_present
                })

           

            st.session_state.voice_attendance_results = (
                pd.DataFrame(results),
                attendance_to_log
            )

  

    if st.session_state.get("voice_attendance_results"):

        st.divider()

        df_results, logs = (
            st.session_state.voice_attendance_results
        )

        show_attendance_result(df_results, logs)