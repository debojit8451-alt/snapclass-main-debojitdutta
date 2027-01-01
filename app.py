import streamlit as st

from src.screens.home_screen import home_screen
from src.screens.teacher_screen import teacher_screen
from src.screens.student_screen import student_screen

from src.components.dialog_auto_enroll import auto_enroll_dialog


def main():

    st.set_page_config(
        page_title="SnapClass - Making Attendance faster using AI",
        page_icon="https://res.cloudinary.com/qoisljnt/image/upload/v1797621520/Snap_Class_AI_open_book_logo.png"
    )



    if 'login_type' not in st.session_state:

        st.session_state['login_type'] = None



    invite_token = st.query_params.get('invite')



    if invite_token:

        st.session_state['login_type'] = 'student'



    match st.session_state['login_type']:

        case 'teacher':
            teacher_screen()

        case 'student':
            student_screen()

        case None:
            home_screen()



    if invite_token:

        if (
            st.session_state.get('is_logged_in')
            and st.session_state.get('user_role') == 'student'
            and 'student_data' in st.session_state
        ):

            auto_enroll_dialog(invite_token)


if __name__ == "__main__":

    main()