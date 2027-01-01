import streamlit as st
import segno
import io


@st.dialog("Share Subject Invitation")
def share_subject_dialog(subject_name, invite_token):

    app_domain = "https://snap-attendance-main.streamlit.app"



    join_url = f"{app_domain}/?invite={invite_token}"

    st.header(subject_name)

    st.info(
        "Invite students using the link or QR code."
    )



    qr = segno.make(join_url)

    out = io.BytesIO()

    qr.save(
        out,
        kind='png',
        scale=10,
        border=4
    )

    col1, col2 = st.columns(2)

  

    with col1:

        st.markdown("### Invitation Link")

        st.code(join_url, language="text")

        st.info(
            "Share this link via WhatsApp or Email."
        )

  

    with col2:

        st.markdown("### Scan to Join")

        st.image(
            out.getvalue(),
            caption="Scan to enroll in this subject"
        )

        st.download_button(
            label="Download QR Code",
            data=out.getvalue(),
            file_name="subject_invitation.png",
            mime="image/png",
            icon=":material/download:",
            width="stretch"
        )