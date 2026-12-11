"""Read the current Streamlit session only when rendering localized copy."""


def english():
    from streamlit import session_state
    return session_state.get("cc_language", "PT") == "EN"
