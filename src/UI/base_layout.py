import streamlit as st

def style_background_home():

    st.markdown("""
        <style>

            .stApp {
                background: linear-gradient(
                    135deg,
                    #0F172A,
                    #312E81,
                    #5B21B6,
                    #4338CA
                ) !important;

                background-size: 400% 400% !important;
                animation: gradientFlow 18s ease infinite;
            }

            @keyframes gradientFlow {

                0% {
                    background-position: 0% 50%;
                }

                50% {
                    background-position: 100% 50%;
                }

                100% {
                    background-position: 0% 50%;
                }

            }

            .stApp div[data-testid="stColumn"] {
                background-color: #E0E3FF !important;
                padding: 2.5rem !important;
                border-radius: 4rem !important;
            }

            .stApp div[data-testid="stColumn"] h2 {
                color: #252A65 !important;
            }

            @media (prefers-reduced-motion: reduce) {
                .stApp {
                    animation: none;
                }
            }

        </style>
    """, unsafe_allow_html=True)

    


def style_background_dashboard():

    st.markdown("""
        <style>
            .stApp {
                background: linear-gradient(
                    135deg,
                    #0F172A 0%,
                    #312E81 50%,
                    #4338CA 100%
                ) !important;
            }
            
            

            .st-key-qr_panel [data-testid="stExpander"] details {
                border: 1px solid #ffffff40 !important;
                border-radius: 12px !important;
                overflow: hidden !important;
            }

            .st-key-qr_panel [data-testid="stExpander"] summary {
                background: linear-gradient(
                    135deg,
                    #5856D6,
                    #C83786
                ) !important;

                color: white !important;
                padding: 14px 18px !important;
                border-radius: 12px !important;
            }

            

            .st-key-qr_panel summary p {
                color: white !important;
                font-weight: 600 !important;
                font-size: 1rem !important;
            }

            

            .st-key-qr_panel summary:hover {
                filter: brightness(1.12);
                transition: all 0.3s ease;
            }
        </style>
                """
            , unsafe_allow_html=True)





def style_base_layout():

    st.markdown("""
        <style>

            @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&display=swap');
            @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@100..900&display=swap');

            /* Hide Streamlit top bar */

            #MainMenu, footer, header {
                visibility: hidden;
            }

            .block-container {
                padding-top: 1.5rem !important;
            }

            /* Original heading styles */

            h1 {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 3.5rem !important;
                line-height: 1.1 !important;
                margin-bottom: 0rem !important;
            }

            h2 {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 2rem !important;
                line-height: 0.9 !important;
                margin-bottom: 0rem !important;
            }

            h3, h4, p {
                font-family: 'Outfit', sans-serif;
            }

            /* Dynamic dashboard headings */

            h2.dashboard-heading {

                font-family: 'Outfit', sans-serif !important;
                font-size: clamp(1.8rem, 4vw, 2.5rem) !important;
                font-weight: 750 !important;
                line-height: 1.2 !important;
                margin-bottom: 20px !important;
                display: inline-block;

                background: linear-gradient(
                    90deg,
                    #FFFFFF,
                    #C4B5FD,
                    #F472B6,
                    #FFFFFF
                );

                background-size: 300% 100%;
                -webkit-background-clip: text;
                background-clip: text;
                -webkit-text-fill-color: transparent;

                animation: headingGradient 10s ease infinite;
            }

            /* Heading animation */

            @keyframes headingGradient {

                0%, 100% {
                    background-position: 0% 50%;
                }

                50% {
                    background-position: 100% 50%;
                }
            }

            @media (prefers-reduced-motion: reduce) {
                h2.dashboard-heading {
                    animation: none;
                }
            }

            

            button {
                border-radius: 1.5rem !important;
                background-color: #5865F2 !important;
                color: white !important;
                padding: 10px 20px !important;
                border: none !important;
                transition: transform 0.25s ease-in-out !important;
            }

            

            button[kind="secondary"] {
                background-color: #EB459E !important;
            }

            

            button[kind="tertiary"] {
                background-color: black !important;
            }

            

            button:hover {
                transform: scale(1.05);
            }

        </style>
    """, unsafe_allow_html=True)