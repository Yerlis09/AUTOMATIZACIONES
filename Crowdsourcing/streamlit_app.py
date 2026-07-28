from time import sleep
import base64
import streamlit as st
from streamlit_ldap_authenticator import Authenticate


st.set_page_config(
    page_title="Crowdsourcing",
    page_icon="🚦",
    layout="wide"
)


st.logo(
    "./assets/Telefónica Blue Positive.png",
    link="https://www.telefonica.co/",
    icon_image="./assets/telefonica-4.svg",
)

with open('./assets/style.css', encoding='utf-8') as f:
    css = f.read()
st.markdown(f'<style>{css}</style>', unsafe_allow_html=True)


def get_base64(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()


def set_background(png_file):
    bin_str = get_base64(png_file)
    page_bg_img = '''
    <style>
        .stApp {
            background-image: url("data:image/png;base64,%s");
            background-size: cover;
        }
    </style>
    ''' % bin_str
    st.markdown(page_bg_img, unsafe_allow_html=True)


def set_footer(png_file):
    bin_str = get_base64(png_file)
    footer = f"""
            <style>
                .footer_hr {{
                    width: 500px;
                    margin: auto;
                }}
                .footer {{
                    position: fixed;
                    left: 0;
                    bottom: 0;
                    width: 100%;
                    background-color: transparent;
                    color: black;
                    text-align: center;
                }}
                .footer_img {{
                    width: 15px;
                    height: 15px;
                    margin-bottom: 4px;
                }}
            </style>
            <div class="footer">
                <hr class="footer_hr">
                <p style="margin-top: 1rem;">Hecho en &nbsp;<a href="https://streamlit.io/"><img class="footer_img" src="data:image/png;base64,{bin_str}" alt="streamlit"/></a> &nbsp;por AIOPs Redes Calidad O&M</p>
            </div>
    """
    st.markdown(footer, unsafe_allow_html=True)


set_background('./assets/telefonica_background.jpg')
set_footer('./assets/streamlit-mark-color.png')

if 'authentication_status' not in st.session_state:
    st.session_state.authentication_status = False

# # Declare the authentication object
auth = Authenticate(
    st.secrets['ldap'],
    st.secrets['session_state_names'],
    st.secrets['auth_cookie'],
    st.secrets['encryptor']
)

st.markdown("<h4 style='text-align: center; color: black;'>Bienvenido al Dashboard de Crowdsourcing</h4>",
            unsafe_allow_html=True)
st.write("")
st.write("")
st.markdown("<p style='text-align: center; color: grey;'>Accede con tu usuario de red (sin dominio NH)</p>",
            unsafe_allow_html=True)

# Login Process
user = auth.login(config={"align": "center"})

if user is not None:
    st.session_state.authentication_status = True
    st.success("Inició sesión correctamente!")
    sleep(0.5)
    st.switch_page("pages/Resumen.py")
