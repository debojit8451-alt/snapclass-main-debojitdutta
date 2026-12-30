import streamlit as st
from html import escape


def subject_card(name, code, section, stats=None, footer_callback=None):

    html = f"""
<div style="background:linear-gradient(135deg,#302B62,#4C3A82); border:1px solid #7565A8; border-left:8px solid #EB459E; padding:25px; border-radius:20px; margin-bottom:20px; box-shadow:0 8px 25px rgba(0,0,0,0.2);">
    <h3 style="margin:0; color:#FFFFFF; font-size:1.5rem;">
        {escape(str(name))}
    </h3>
    <p style="color:#E0E3FF; margin:10px 0;">
        Code :
        <span style="background:#E0E3FF; color:#4338CA; padding:2px 8px; border-radius:5px;">
            {escape(str(code))}
        </span>
        | Section : {escape(str(section))}
    </p>
"""

    if stats:

        html += '<div style="display:flex; gap:8px; flex-wrap:wrap;">'

        for icon, label, value in stats:

            html += f"""
<div style="background:#63518F; color:#FFFFFF; padding:8px 14px; border-radius:12px; font-size:0.9rem;">
    {escape(str(icon))} <b>{escape(str(value))}</b> {escape(str(label))}
</div>"""

        html += "</div>"

    html += "</div>"

    st.markdown(html, unsafe_allow_html=True)

    if footer_callback:
        footer_callback()