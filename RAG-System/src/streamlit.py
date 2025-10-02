import time

import streamlit as st

import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ragbot_factory import get_ragbot, get_initialization_status

def run_chat(ragbot):
    st.title("MaStR Chatbot-Demonstrator")

    if "user_group" not in st.session_state:
        st.write("Hallo! Willkommen beim MaStR Chatbot.")
        user_group = st.radio(
            "Sind Sie ein Netzbetreiber?",
            ["Ja", "Nein"]
        )
        if st.button("Bestätigen"):
            st.session_state.user_group = "Netzbetreiber" if user_group == "Ja" else "Sonstiges"
            st.rerun()
    else:
        user_group = st.session_state.user_group
        if user_group == "Netzbetreiber":
            st.write("Hallo Netzbetreiber! Willkommen beim MaStR RAGBot. Welche Frage haben Sie?")
        else:
            st.write("Hallo! Willkommen beim MaStR RAGBot. Welche Frage haben Sie?")

    if "user_group" in st.session_state:
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["text"])
        user_input = st.chat_input("Ihre Frage...")
        if user_input:
            # User-Nachricht hinzufügen
            st.chat_message("user").markdown(user_input)
            answer = "Leider ist ein Fehler aufgetreten."
            with st.spinner("Einen kleinen Moment bitte..."):
                answer = ragbot.call_chat(user_input).content
            st.session_state.chat_history.append({"role": "user", "text": user_input})
            # Bot-Antwort hinzufügen
            st.session_state.chat_history.append({"role": "assistant", "text": answer})
            st.rerun()

def show_init_message(state, remaining):
    if state == 0:
        st.write("Der Chatbot wird initialisiert. Bitte warten...")
    elif state == 1:
        remaining_string = f"ca. {int(remaining / 60 / 60)} Stunden und {int((remaining / 60) % 60)} Minuten verbleibend" if remaining > 3600 else \
            f"ca. {int(remaining / 60)} Minuten verbleibend"
        st.warning(
            f"Der Chatbot wird initialisiert. Bitte warten... ({remaining_string})")
    time.sleep(60)
    st.rerun()

if __name__ == "__main__":
    ragbot = get_ragbot()
    if ragbot is None:
        state, remaining = get_initialization_status()
        show_init_message(state, remaining)
    else:
        run_chat(ragbot)
