
import csv
from pathlib import Path
from datetime import datetime


class ReportGenerator:

    def export_session_report(self, session, metrics, events, attention_statistics):
        reports_dir = Path(__file__).resolve().parent.parent / "reports"
        reports_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = reports_dir / f"session_report_{timestamp}.csv"

        with open(file_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow(["AI Study Focus Tracker - Session Report"])
            writer.writerow([])

            writer.writerow(["SESSION DETAILS"])
            writer.writerow(["Mode", session.get("mode", "Study")])
            writer.writerow(["Start Time", session.get("start_time", "")])
            writer.writerow(["End Time", session.get("end_time", "")])
            writer.writerow([
                "Duration (seconds)",
                session.get("duration_seconds", 0)
            ])

            writer.writerow([])
            writer.writerow(["SESSION METRICS"])

            for key, value in metrics.items():
                writer.writerow([key, value])

            writer.writerow([])
            writer.writerow(["ATTENTION STATISTICS"])
            writer.writerow(["State", "Percentage"])

            for state, percentage in attention_statistics.items():
                writer.writerow([state, percentage])

            writer.writerow([])
            writer.writerow(["RECORDED EVENTS"])
            writer.writerow(["Event", "Timestamp", "Duration (seconds)"])

            for event in events:
                writer.writerow([
                    event.get("event", ""),
                    event.get("timestamp", ""),
                    event.get("duration_seconds", 0)
                ])

        return file_path
