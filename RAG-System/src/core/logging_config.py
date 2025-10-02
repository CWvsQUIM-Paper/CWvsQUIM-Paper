import logging
import os
import streamlit as st


class StreamlitHandler(logging.Handler):
    def emit(self, record):
        log_entry = self.format(record)
        #st.text(log_entry)


def setup_logging(log_file="logs/app.log", level=logging.INFO):
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logger = logging.getLogger()
    logger.setLevel(level)
    logging.getLogger("httpx").setLevel(logging.WARNING)

    # Entferne alte Handler (z. B. beim mehrfachen Aufruf in Jupyter)
    if logger.hasHandlers():
        logger.handlers.clear()

    # StreamHandler für Konsole
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    console_handler.setFormatter(console_formatter)

    # FileHandler für Datei
    file_handler = logging.FileHandler(log_file, mode='a')
    file_formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(name)s - %(message)s")
    file_handler.setFormatter(file_formatter)

    # Streamlit-Handler
    streamlit_handler = StreamlitHandler()
    streamlit_handler.setFormatter(console_formatter)

    # Handler hinzufügen
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.addHandler(streamlit_handler)  # in Streamlit-App
