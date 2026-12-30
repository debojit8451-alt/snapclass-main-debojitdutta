import streamlit as st

def header_home():

    logo_url = "https://res.cloudinary.com/qoisljnt/image/upload/v1797621520/Snap_Class_AI_open_book_logo.png"

    st.markdown(f"""
        <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; margin-bottom:30px; margin-top:30px">
            <img src = '{logo_url}' style="height: 100px;" />
            <h1 style='text-align:center; color: #E0E3FF'>SNAP<br/>CLASS</h1>
        </div>
                
                """, unsafe_allow_html=True)

def header_dashboard():

    logo_url = "https://res.cloudinary.com/qoisljnt/image/upload/v1797621520/Snap_Class_AI_open_book_logo.png"

    st.markdown(f"""
        <div style="display:flex; align-items:center; justify-content:center; gap:10px;">
            <img src="{logo_url}" style="height:85px; flex-shrink:0;" />
            <h2 style="text-align:left; white-space:nowrap; flex-shrink:0; font-size:1.8rem !important; line-height:1.1 !important; background:linear-gradient(120deg, #FFFFFF, #A5B4FC, #EB459E); -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent;">
                SNAP<br/>CLASS
            </h2>
        </div>
                """, unsafe_allow_html=True)