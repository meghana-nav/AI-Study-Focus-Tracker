
from datetime import datetime, timedelta
from collections import defaultdict
from io import BytesIO, StringIO
import csv

import streamlit as st
from streamlit_webrtc import webrtc_streamer

from database.db_manager import DatabaseManager
from study.session_manager import SessionManager
from study.webrtc_processor import StudyVideoProcessor
from study.exam_webrtc_processor import ExamVideoProcessor


# =================================
# PAGE CONFIGURATION
# =================================

st.set_page_config(
    page_title="AI Study Focus Tracker",
    page_icon="🎯",
    layout="wide"
)


# =================================
# WEBRTC CONFIGURATION
# =================================

RTC_CONFIGURATION = {
    "iceServers": [
        {
            "urls": [
                "stun:stun.l.google.com:19302"
            ]
        }
    ]
}


# =================================
# INITIALIZATION
# =================================

db = DatabaseManager()


def initialize_state(key, default_value):

    if key not in st.session_state:
        st.session_state[key] = default_value


initialize_state("page", "Dashboard")

initialize_state("study_manager", SessionManager())
initialize_state("study_status", "idle")
initialize_state("study_session_id", None)
initialize_state("study_generation", 0)
initialize_state("last_study_summary", None)

initialize_state("exam_manager", SessionManager())
initialize_state("exam_status", "idle")
initialize_state("exam_session_id", None)
initialize_state("exam_generation", 0)
initialize_state("last_exam_summary", None)


# =================================
# HELPER FUNCTIONS
# =================================

def current_timestamp():

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def start_database_session(mode):

    return db.create_session(
        mode,
        current_timestamp()
    )


def save_finished_session(session_id, manager, events):

    duration = manager.get_elapsed_time()

    db.end_session(
        session_id,
        current_timestamp(),
        duration
    )

    db.save_events(
        session_id,
        events
    )

    return duration


def format_duration(seconds):

    seconds = int(seconds or 0)

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    remaining_seconds = seconds % 60

    if hours > 0:
        return f"{hours}h {minutes}m"

    if minutes > 0:
        return f"{minutes}m {remaining_seconds}s"

    return f"{remaining_seconds}s"


def convert_to_csv(data):

    output = StringIO()

    if not data:
        return ""

    fieldnames = list(data[0].keys())

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(data)

    return output.getvalue()


def create_pdf_report(session, events, attention):

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        HRFlowable
    )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            "AI Study Focus Tracker",
            styles["Title"]
        )
    )

    content.append(
        Paragraph(
            "Individual Session Report",
            styles["Heading2"]
        )
    )

    content.append(Spacer(1, 10))

    content.append(
        Paragraph(
            "Session Information",
            styles["Heading2"]
        )
    )

    session_data = [
        ["Session ID", str(session["id"])],
        ["Mode", str(session["mode"])],
        ["Start Time", str(session.get("start_time") or "Not available")],
        ["End Time", str(session.get("end_time") or "Not available")],
        [
            "Duration",
            format_duration(session.get("duration_seconds"))
        ],
        ["Total Events", str(len(events))]
    ]

    session_table = Table(
        session_data,
        colWidths=[45 * mm, 120 * mm]
    )

    session_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    content.append(session_table)
    content.append(Spacer(1, 15))

    # EVENTS

    content.append(
        Paragraph(
            "Detected Events",
            styles["Heading2"]
        )
    )

    if events:

        event_data = [
            ["Event", "Timestamp", "Duration (seconds)"]
        ]

        for event in events:

            event_data.append([
                str(event.get("event_type", event.get("event", ""))),
                str(event.get("timestamp", "")),
                str(event.get("duration_seconds", 0))
            ])

        event_table = Table(
            event_data,
            colWidths=[55 * mm, 65 * mm, 45 * mm],
            repeatRows=1
        )

        event_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
            ])
        )

        content.append(event_table)

    else:

        content.append(
            Paragraph(
                "No events recorded.",
                styles["Normal"]
            )
        )

    content.append(Spacer(1, 15))

    # ATTENTION

    content.append(
        Paragraph(
            "Attention Statistics",
            styles["Heading2"]
        )
    )

    if attention:

        attention_data = [
            ["Attention State", "Percentage"]
        ]

        for record in attention:

            percentage = float(
                record.get("duration_seconds", 0) or 0
            )

            attention_data.append([
                str(record.get("state", "")),
                f"{percentage:.1f}%"
            ])

        attention_table = Table(
            attention_data,
            colWidths=[90 * mm, 75 * mm],
            repeatRows=1
        )

        attention_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 7)
            ])
        )

        content.append(attention_table)

    else:

        content.append(
            Paragraph(
                "No attention statistics available for this session.",
                styles["Normal"]
            )
        )

    content.append(Spacer(1, 20))

    content.append(
        HRFlowable(
            width="100%",
            thickness=0.5,
            color=colors.grey
        )
    )

    content.append(Spacer(1, 8))

    content.append(
        Paragraph(
            "Note: Monitoring events are indicators for review, "
            "not proof of distraction or cheating.",
            styles["Italic"]
        )
    )

    document.build(content)

    buffer.seek(0)

    return buffer.getvalue()


# =================================
# SIDEBAR
# =================================

st.sidebar.title("🎯 Focus Tracker")

st.sidebar.caption(
    "AI-powered Study & Exam Monitoring"
)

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

st.sidebar.caption(
    "AI Study Focus Tracker v1.0"
)


# =================================
# DASHBOARD
# =================================

if page == "Dashboard":

    st.title("🎯 AI Study Focus Tracker")

    st.subheader(
        "Your personal study productivity dashboard"
    )

    sessions = db.get_sessions()

    total_sessions = len(sessions)

    study_sessions = [
        s for s in sessions
        if s["mode"] == "Study"
    ]

    exam_sessions = [
        s for s in sessions
        if s["mode"] == "Exam"
    ]

    total_study_time = sum(
        s["duration_seconds"] or 0
        for s in study_sessions
    )

    total_exam_time = sum(
        s["duration_seconds"] or 0
        for s in exam_sessions
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Sessions", total_sessions)
    col2.metric("Study Sessions", len(study_sessions))
    col3.metric("Exam Sessions", len(exam_sessions))
    col4.metric("Total Study Time", format_duration(total_study_time))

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

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### 📚 Study Mode")

        st.write(
            "Monitor estimated visual attention, "
            "eye status and distraction events."
        )

    with col2:

        st.markdown("### 📝 Exam Mode")

        st.write(
            "Monitor face presence, multiple faces "
            "and looking-away events."
        )


# =================================
# STUDY MODE
# =================================

elif page == "Study Mode":

    st.title("📚 Study Mode")

    st.write(
        "Track your study sessions and estimated "
        "visual attention using your webcam."
    )

    manager = st.session_state.study_manager

    if st.session_state.study_status == "idle":

        st.info("Ready to start your study session?")

        if st.button("Start Study Session", type="primary"):

            manager.start_session()

            session_id = start_database_session("Study")

            st.session_state.study_session_id = session_id
            st.session_state.study_generation += 1
            st.session_state.last_study_summary = None
            st.session_state.study_status = "running"

            st.rerun()

    if st.session_state.study_status in ["running", "paused"]:

        if st.session_state.study_status == "running":
            st.success("Study session is running.")
        else:
            st.warning("Study session is paused.")

        st.subheader("Study Webcam Monitoring")

        webrtc_ctx = webrtc_streamer(
            key=f"study-camera-{st.session_state.study_generation}",

            video_processor_factory=lambda: StudyVideoProcessor(
                manager
            ),

            media_stream_constraints={
                "video": True,
                "audio": False
            },

            rtc_configuration=RTC_CONFIGURATION,

            async_processing=True
        )

        st.divider()

        col1, col2, col3 = st.columns(3)

        with col1:

            if st.session_state.study_status == "running":

                if st.button("Pause Session"):

                    manager.pause_session()
                    st.session_state.study_status = "paused"

                    st.rerun()

        with col2:

            if st.session_state.study_status == "paused":

                if st.button("Resume Session"):

                    manager.resume_session()
                    st.session_state.study_status = "running"

                    st.rerun()

        with col3:

            if st.button("End Session", type="primary"):

                manager.end_session()

                processor = webrtc_ctx.video_processor

                if processor is not None:

                    events = processor.focus_tracker.end_tracking()

                    statistics = (
                        processor.attention_engine.get_statistics()
                    )

                    processor.close()

                else:

                    events = []
                    statistics = {}

                session_id = st.session_state.study_session_id

                save_finished_session(
                    session_id,
                    manager,
                    events
                )

                if statistics:

                    db.save_attention_records(
                        session_id,
                        statistics
                    )

                st.session_state.last_study_summary = {
                    "duration": manager.get_formatted_time(),
                    "events": len(events),
                    "statistics": statistics
                }

                st.session_state.study_status = "idle"
                st.session_state.study_session_id = None

                st.rerun()

    if (
        st.session_state.study_status == "idle"
        and st.session_state.last_study_summary is not None
    ):

        summary = st.session_state.last_study_summary

        st.divider()

        st.subheader("Last Study Session Summary")

        col1, col2 = st.columns(2)

        col1.metric("Session Duration", summary["duration"])
        col2.metric("Distraction Events", summary["events"])

        for state, percentage in summary["statistics"].items():

            percentage = max(0, min(100, float(percentage)))

            st.write(f"**{state}** — {percentage:.1f}%")

            st.progress(int(round(percentage)))


# =================================
# EXAM MODE
# =================================

elif page == "Exam Mode":

    st.title("📝 Exam Mode")

    st.write(
        "Monitor exam sessions and record events for later review."
    )

    st.warning(
        "Exam monitoring flags are indicators for review, "
        "not proof of cheating."
    )

    manager = st.session_state.exam_manager

    if st.session_state.exam_status == "idle":

        st.info("Ready to start your exam monitoring session?")

        if st.button("Start Exam Monitoring", type="primary"):

            manager.start_session()

            session_id = start_database_session("Exam")

            st.session_state.exam_session_id = session_id
            st.session_state.exam_generation += 1
            st.session_state.last_exam_summary = None
            st.session_state.exam_status = "running"

            st.rerun()

    if st.session_state.exam_status in ["running", "paused"]:

        if st.session_state.exam_status == "running":
            st.success("Exam monitoring is running.")
        else:
            st.warning("Exam monitoring is paused.")

        st.subheader("Exam Webcam Monitoring")

        exam_ctx = webrtc_streamer(
            key=f"exam-camera-{st.session_state.exam_generation}",

            video_processor_factory=lambda: ExamVideoProcessor(
                manager
            ),

            media_stream_constraints={
                "video": True,
                "audio": False
            },

            rtc_configuration=RTC_CONFIGURATION,

            async_processing=True
        )

        st.divider()

        col1, col2, col3 = st.columns(3)

        with col1:

            if st.session_state.exam_status == "running":

                if st.button("Pause Exam"):

                    manager.pause_session()
                    st.session_state.exam_status = "paused"

                    st.rerun()

        with col2:

            if st.session_state.exam_status == "paused":

                if st.button("Resume Exam"):

                    manager.resume_session()
                    st.session_state.exam_status = "running"

                    st.rerun()

        with col3:

            if st.button("End Exam", type="primary"):

                manager.end_session()

                processor = exam_ctx.video_processor

                if processor is not None:

                    events = processor.get_events()

                    processor.close()

                else:

                    events = []

                session_id = st.session_state.exam_session_id

                save_finished_session(
                    session_id,
                    manager,
                    events
                )

                st.session_state.last_exam_summary = {
                    "duration": manager.get_formatted_time(),
                    "event_count": len(events),
                    "events": events
                }

                st.session_state.exam_status = "idle"
                st.session_state.exam_session_id = None

                st.rerun()

    if (
        st.session_state.exam_status == "idle"
        and st.session_state.last_exam_summary is not None
    ):

        summary = st.session_state.last_exam_summary

        st.divider()

        st.subheader("Last Exam Session Summary")

        col1, col2 = st.columns(2)

        col1.metric("Exam Duration", summary["duration"])
        col2.metric("Flagged Events", summary["event_count"])

        if summary["events"]:

            st.dataframe(
                summary["events"],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success("No events were recorded during this exam.")


# =================================
# ANALYTICS
# =================================

elif page == "Analytics":

    st.title("📊 Analytics Dashboard")

    st.write(
        "Understand your study habits and exam monitoring history."
    )

    sessions = db.get_sessions()

    if not sessions:

        st.info("No session data available yet.")

    else:

        study_sessions = [
            s for s in sessions
            if s["mode"] == "Study"
        ]

        exam_sessions = [
            s for s in sessions
            if s["mode"] == "Exam"
        ]

        total_study_time = sum(
            s["duration_seconds"] or 0
            for s in study_sessions
        )

        total_exam_time = sum(
            s["duration_seconds"] or 0
            for s in exam_sessions
        )

        total_time = total_study_time + total_exam_time

        average_duration = (
            total_time / len(sessions)
            if sessions else 0
        )

        st.subheader("Overall Performance")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Sessions", len(sessions))
        col2.metric("Study Sessions", len(study_sessions))
        col3.metric("Exam Sessions", len(exam_sessions))
        col4.metric("Average Duration", format_duration(average_duration))

        st.divider()

        st.subheader("Study vs Exam Time")

        study_percentage = (
            100 * total_study_time / total_time
            if total_time else 0
        )

        exam_percentage = (
            100 * total_exam_time / total_time
            if total_time else 0
        )

        st.write(
            f"📚 **Study Time:** {format_duration(total_study_time)}"
        )
        st.progress(int(study_percentage))

        st.write(
            f"📝 **Exam Time:** {format_duration(total_exam_time)}"
        )
        st.progress(int(exam_percentage))

        st.divider()

        st.subheader("Recent Daily Activity")

        daily_activity = defaultdict(int)

        for session in sessions:

            start_time = session.get("start_time")

            if not start_time:
                continue

            try:

                session_date = datetime.strptime(
                    str(start_time)[:19],
                    "%Y-%m-%d %H:%M:%S"
                ).date()

                daily_activity[session_date] += (
                    session["duration_seconds"] or 0
                )

            except (ValueError, TypeError):
                continue

        today = datetime.now().date()

        for days_ago in range(6, -1, -1):

            day = today - timedelta(days=days_ago)

            seconds = daily_activity.get(day, 0)

            minutes = int(seconds // 60)

            st.write(
                f"**{day.strftime('%d %b %Y')}** — {minutes} minutes"
            )

            st.progress(
                min(100, int(minutes / 120 * 100))
            )

        st.caption(
            "Daily activity progress uses 2 hours as its reference target."
        )

        st.divider()

        st.subheader("Distraction and Exam Events")

        event_counts = defaultdict(int)

        for session in sessions:

            events = db.get_session_events(session["id"])

            for event in events:

                event_type = event.get("event_type")

                if event_type:
                    event_counts[event_type] += 1

        if event_counts:

            for event_name, count in sorted(
                event_counts.items(),
                key=lambda item: item[1],
                reverse=True
            ):

                st.write(f"**{event_name}** — {count} events")

        else:

            st.info("No distraction or exam events recorded yet.")

        st.divider()

        st.subheader("Study Attention Statistics")

        study_attention = defaultdict(list)

        for session in study_sessions:

            records = db.get_session_attention(session["id"])

            for record in records:

                state = record.get("state")
                percentage = record.get("duration_seconds")

                if state and percentage is not None:

                    study_attention[state].append(float(percentage))

        if study_attention:

            for state, values in study_attention.items():

                average = sum(values) / len(values)

                average = max(0, min(100, average))

                st.write(f"**{state}** — {average:.1f}%")

                st.progress(int(round(average)))

        else:

            st.info("No study attention statistics available yet.")

        st.divider()

        st.subheader("Complete Session History")

        st.dataframe(
            sessions,
            use_container_width=True,
            hide_index=True
        )


# =================================
# REPORTS
# =================================

elif page == "Reports":

    st.title("📄 Session Reports")

    st.write(
        "Explore detailed study and exam session performance, "
        "attention statistics and monitoring events."
    )

    sessions = db.get_sessions()

    if not sessions:

        st.info(
            "No reports available yet. Complete a session first."
        )

    else:

        # ---------------------------------
        # OVERALL REPORT SUMMARY
        # ---------------------------------

        st.subheader("Overall Report Summary")

        total_sessions = len(sessions)

        study_sessions = [
            s for s in sessions
            if s["mode"] == "Study"
        ]

        exam_sessions = [
            s for s in sessions
            if s["mode"] == "Exam"
        ]

        total_duration = sum(
            float(s["duration_seconds"] or 0)
            for s in sessions
        )

        total_events = 0

        for session in sessions:

            total_events += len(
                db.get_session_events(session["id"])
            )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Sessions", total_sessions)
        col2.metric("Study Sessions", len(study_sessions))
        col3.metric("Exam Sessions", len(exam_sessions))
        col4.metric("Total Events", total_events)

        st.metric(
            "Total Monitoring Time",
            format_duration(total_duration)
        )

        st.divider()

        # ---------------------------------
        # EXPORT SESSION HISTORY
        # ---------------------------------

        st.subheader("Export Session History")

        sessions_csv = convert_to_csv(sessions)

        st.download_button(
            label="📥 Download All Sessions (CSV)",
            data=sessions_csv,
            file_name="all_session_history.csv",
            mime="text/csv"
        )

        st.divider()

        # ---------------------------------
        # COMPLETE SESSION HISTORY
        # ---------------------------------

        st.subheader("Complete Session History")

        st.dataframe(
            sessions,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # ---------------------------------
        # SELECT INDIVIDUAL SESSION
        # ---------------------------------

        st.subheader("Generate Individual Session Report")

        session_ids = [
            session["id"]
            for session in sessions
        ]

        selected_id = st.selectbox(
            "Choose a session to analyze",
            session_ids,
            format_func=lambda x: (
                f"Session {x} - "
                f"{next(
                    s['mode']
                    for s in sessions
                    if s['id'] == x
                )}"
            )
        )

        selected_session = next(
            s for s in sessions
            if s["id"] == selected_id
        )

        events = db.get_session_events(selected_id)

        attention = db.get_session_attention(selected_id)

        # ---------------------------------
        # SESSION OVERVIEW
        # ---------------------------------

        st.divider()

        st.subheader("Session Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Session Mode",
            selected_session["mode"]
        )

        col2.metric(
            "Session Duration",
            format_duration(
                selected_session["duration_seconds"]
            )
        )

        col3.metric(
            "Total Events",
            len(events)
        )

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Start Time**")

            st.write(
                selected_session.get("start_time")
                or "Not available"
            )

        with col2:

            st.write("**End Time**")

            st.write(
                selected_session.get("end_time")
                or "Not available"
            )

        # ---------------------------------
        # ATTENTION ANALYSIS
        # ---------------------------------

        st.divider()

        st.subheader("Attention Analysis")

        if attention:

            for record in attention:

                state = record["state"]

                percentage = float(
                    record["duration_seconds"] or 0
                )

                percentage = max(
                    0,
                    min(100, percentage)
                )

                st.write(
                    f"**{state}** — {percentage:.1f}%"
                )

                st.progress(
                    int(round(percentage))
                )

            attention_csv = convert_to_csv(attention)

            st.download_button(
                label="📥 Download Attention Statistics (CSV)",
                data=attention_csv,
                file_name=f"attention_session_{selected_id}.csv",
                mime="text/csv"
            )

        else:

            st.info(
                "No attention statistics were saved for this session."
            )

        # ---------------------------------
        # EVENT ANALYSIS
        # ---------------------------------

        st.divider()

        st.subheader("Distraction and Monitoring Event Analysis")

        if events:

            event_counts = defaultdict(int)

            for event in events:

                event_name = event.get(
                    "event_type",
                    event.get("event", "Unknown")
                )

                event_counts[event_name] += 1

            st.write("**Event Breakdown**")

            for event_name, count in event_counts.items():

                st.write(
                    f"**{event_name}** — {count} occurrence(s)"
                )

            st.divider()

            st.write("**Detailed Event Timeline**")

            st.dataframe(
                events,
                use_container_width=True,
                hide_index=True
            )

            events_csv = convert_to_csv(events)

            st.download_button(
                label="📥 Download Event Details (CSV)",
                data=events_csv,
                file_name=f"events_session_{selected_id}.csv",
                mime="text/csv"
            )

        else:

            st.success(
                "No monitoring events were recorded in this session."
            )

        # ---------------------------------
        # PDF REPORT
        # ---------------------------------

        st.divider()

        st.subheader("Download Professional PDF Report")

        try:

            pdf_data = create_pdf_report(
                selected_session,
                events,
                attention
            )

            st.download_button(
                label="📄 Download Session PDF Report",
                data=pdf_data,
                file_name=f"AI_Study_Report_{selected_id}.pdf",
                mime="application/pdf",
                type="primary"
            )

        except ImportError:

            st.error(
                "ReportLab is missing. Run: pip install reportlab"
            )
