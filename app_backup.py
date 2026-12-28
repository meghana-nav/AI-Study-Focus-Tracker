
import streamlit as st

from database.db_manager import DatabaseManager


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Study Focus Tracker",
    page_icon="🎯",
    layout="wide"
)


# --------------------------------------------------
# INITIALIZATION
# --------------------------------------------------

db = DatabaseManager()

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("🎯 Focus Tracker")
st.sidebar.caption("AI-powered Study & Exam Monitoring")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Study Mode",
        "Exam Mode",
        "Analytics",
        "Reports"
    ]
)

st.session_state.page = page

st.sidebar.divider()
st.sidebar.caption("AI Study Focus Tracker v1.0")


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

if page == "Dashboard":

    st.title("🎯 AI Study Focus Tracker")
    st.subheader("Your personal study productivity dashboard")

    sessions = db.get_sessions()

    total_sessions = len(sessions)

    total_study = sum(
        1 for session in sessions
        if session["mode"] == "Study"
    )

    total_exam = sum(
        1 for session in sessions
        if session["mode"] == "Exam"
    )

    total_duration = sum(
        session["duration_seconds"] or 0
        for session in sessions
    )

    hours = int(total_duration // 3600)
    minutes = int((total_duration % 3600) // 60)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Sessions", total_sessions)
    col2.metric("Study Sessions", total_study)
    col3.metric("Exam Sessions", total_exam)
    col4.metric("Total Study Time", f"{hours}h {minutes}m")

    st.divider()

    st.subheader("Recent Sessions")

    if sessions:
        st.dataframe(
            sessions[:5],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No sessions recorded yet.")

    st.divider()

    st.subheader("Getting Started")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📚 Study Mode")
        st.write(
            "Monitor estimated visual attention, "
            "eye status, and distraction events."
        )

    with col2:
        st.markdown("### 📝 Exam Mode")
        st.write(
            "Monitor face presence, multiple faces, "
            "and looking-away events."
        )


# --------------------------------------------------
# STUDY MODE PAGE
# --------------------------------------------------

elif page == "Study Mode":

    st.title("📚 Study Mode")
    st.write(
        "Track your study sessions and estimated "
        "visual attention."
    )

    st.info("Study Mode integration is coming next.")


# --------------------------------------------------
# EXAM MODE PAGE
# --------------------------------------------------

elif page == "Exam Mode":

    st.title("📝 Exam Mode")
    st.write(
        "Monitor exam sessions and record events "
        "for later review."
    )

    st.warning(
        "Exam monitoring flags are indicators for review, "
        "not proof of cheating."
    )

    st.info("Exam Mode integration is coming next.")


# --------------------------------------------------
# ANALYTICS PAGE
# --------------------------------------------------

elif page == "Analytics":

    st.title("📊 Analytics")
    st.write("Explore your historical study performance.")

    sessions = db.get_sessions()

    if sessions:
        st.dataframe(
            sessions,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No historical data available yet.")


# --------------------------------------------------
# REPORTS PAGE
# --------------------------------------------------

elif page == "Reports":

    st.title("📄 Session Reports")
    st.write("View your saved session records.")

    sessions = db.get_sessions()

    if sessions:
        st.dataframe(
            sessions,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No reports available yet.")
