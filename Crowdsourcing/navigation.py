import streamlit as st
from time import sleep
from streamlit_ldap_authenticator import Authenticate
from streamlit.runtime.scriptrunner import get_script_run_ctx
from streamlit.source_util import get_pages


auth = Authenticate(
    st.secrets['ldap'],
    st.secrets['session_state_names'],
    st.secrets['auth_cookie'],
    st.secrets['encryptor']
)


def get_current_page_name():
    ctx = get_script_run_ctx()
    if ctx is None:
        raise RuntimeError("Couldn't get script context")

    pages = get_pages("")

    return pages[ctx.page_script_hash]["page_name"]


def make_sidebar_up(auth_status):
    with st.sidebar:
        # st.subheader("Calidad Red Móvil")
        # st.write("")

        if auth_status is not None:
            st.write("")
            st.page_link("pages/Resumen.py",
                         label="Resumen Cumplimiento", icon=":material/data_info_alert:")
            st.page_link("pages/Prediccion.py",
                         label="Predicción Cumplimiento", icon=":material/line_axis:")
            st.page_link("pages/Seguimiento.py",
                         label="Seguimiento Ámbito", icon=":material/public:")
            st.page_link("pages/Cumplimiento.py",
                         label="Cumplimiento Ámbito", icon=":material/check_circle:")
            st.page_link("pages/Estadisticas_Generales.py",
                         label="Estadísticas Generales", icon=":material/monitoring:")
            st.divider()
        elif get_current_page_name() != "streamlit_app":
            # If anyone tries to access a secret page without being logged in,
            # redirect them to the login page
            st.switch_page("streamlit_app.py")


def make_sidebar_down():
    # Login Process
    user = auth.login()
    if user is None:
        st.stop()
    with st.sidebar:
        st.divider()
        auth.createLogoutForm(login_page="streamlit_app.py")
