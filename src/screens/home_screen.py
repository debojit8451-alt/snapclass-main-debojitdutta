import streamlit as st
from src.components.header import header_home
from src.UI.base_layout import style_base_layout, style_background_home
from src.components.footer import footer_home
def home_screen():

    header_home()
    style_background_home()
    style_base_layout()

    col1,col2 = st.columns(2, gap="xlarge")

    with col1:
        st.header("I'm Student")
        st.image("https://res.cloudinary.com/qoisljnt/image/upload/v1797616646/Student_learning_with_laptop_and_textbooks.png", width=120)
        if st.button('Student Portal', type='primary', icon=':material/arrow_forward:', icon_position='right'):
            st.session_state['login_type'] = 'student'
            st.rerun()
    with col2:
        st.header("I'm Teacher")
        st.image("https://res.cloudinary.com/qoisljnt/image/upload/v1797616717/Confident_teacher_with_digital_whiteboard.png", width=120)
        if st.button('Teacher Portal', type='primary', icon=':material/arrow_forward:', icon_position='right'):
            st.session_state['login_type'] = 'teacher'
            st.rerun()

    footer_home()

