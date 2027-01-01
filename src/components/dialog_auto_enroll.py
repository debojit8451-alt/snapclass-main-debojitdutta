import streamlit as st
import time

from src.database.db import (
    get_subject_by_invite_token,
    is_student_enrolled,
    enroll_student_to_subject
)


@st.dialog("Subject Invitation")
def auto_enroll_dialog(invite_token):



    if not st.session_state.get("student_data"):

        st.warning("Please log in as a student first.")
        return

    student_id = st.session_state.student_data['student_id']



    subject = get_subject_by_invite_token(invite_token)

    if not subject:

        st.error("Invalid invitation link!")

        if st.button("Close"):

            st.query_params.clear()
            st.rerun()

        return

    subject_id = subject['subject_id']



    if is_student_enrolled(student_id, subject_id):

        st.info("You are already enrolled in this subject!")

        if st.button("Got it!"):

            st.query_params.clear()
            st.rerun()

        return



    st.subheader(subject['name'])

    st.write(f"Subject Code: {subject['subject_code']}")

    st.markdown(
        f"Would you like to enroll in **{subject['name']}**?"
    )

    col1, col2 = st.columns(2)



    with col1:

        if st.button(
            "No Thanks",
            type="secondary",
            width="stretch"
        ):

            st.query_params.clear()
            st.rerun()



    with col2:

        if st.button(
            "Confirm Enrollment",
            type="primary",
            width="stretch"
        ):

            try:

                response = enroll_student_to_subject(
                    student_id,
                    subject_id
                )

                if response:

                    st.success("Successfully enrolled!")

                    st.query_params.clear()

                    time.sleep(2)

                    st.rerun()

                else:

                    st.info(
                        "You are already enrolled in this subject."
                    )

                    st.query_params.clear()
                    st.rerun()

            except Exception:

                st.error(
                    "Enrollment failed. Please try again."
                )