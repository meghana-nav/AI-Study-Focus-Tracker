
class MetricsCalculator:

    def calculate_attention_percentage(self, attention_statistics):
        total = sum(attention_statistics.values())

        if total == 0:
            return 0.0

        attentive_time = attention_statistics.get(
            "Visually Attentive", 0
        )

        return round(attentive_time / total * 100, 2)

    def calculate_distraction_count(self, events):
        return len(events)

    def calculate_total_distraction_time(self, events):
        total = sum(
            event.get("duration_seconds", 0)
            for event in events
        )

        return round(total, 2)

    def calculate_average_distraction_duration(self, events):
        if not events:
            return 0.0

        total = self.calculate_total_distraction_time(events)

        return round(total / len(events), 2)

    def generate_session_metrics(self, attention_statistics, events):
        return {
            "attention_percentage": self.calculate_attention_percentage(
                attention_statistics
            ),
            "distraction_count": self.calculate_distraction_count(
                events
            ),
            "total_distraction_time": self.calculate_total_distraction_time(
                events
            ),
            "average_distraction_duration": self.calculate_average_distraction_duration(
                events
            )
        }
