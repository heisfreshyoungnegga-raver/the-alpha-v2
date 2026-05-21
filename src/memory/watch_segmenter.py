from typing import Any


class WatchSegmenter:
    def segment_events(self, events: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not events:
            return []
        segments = []
        current_segment: list[dict[str, Any]] = [events[0]]
        gap_threshold_ms = 2000

        for i in range(1, len(events)):
            gap = events[i]["offset_ms"] - events[i - 1]["offset_ms"]
            if gap > gap_threshold_ms:
                if current_segment:
                    segments.append(self._summarize_segment(current_segment))
                current_segment = [events[i]]
            else:
                current_segment.append(events[i])

        if current_segment:
            segments.append(self._summarize_segment(current_segment))

        return segments

    def _summarize_segment(self, events: list[dict[str, Any]]) -> dict[str, Any]:
        event_types = [e["type"] for e in events]
        most_common = max(set(event_types), key=event_types.count) if event_types else "unknown"
        return {
            "action": most_common,
            "steps": len(events),
            "duration_ms": events[-1]["offset_ms"] - events[0]["offset_ms"],
            "events": events,
            "summary": f"{most_common} ({len(events)} sub-steps)",
        }

    def merge_segments(self, segments: list[dict[str, Any]]) -> list[dict[str, Any]]:
        merged = []
        i = 0
        while i < len(segments):
            current = segments[i]
            if i + 1 < len(segments):
                next_seg = segments[i + 1]
                if current["action"] == next_seg["action"]:
                    current["steps"] += next_seg["steps"]
                    current["duration_ms"] += next_seg["duration_ms"]
                    current["events"].extend(next_seg["events"])
                    i += 2
                    merged.append(current)
                    continue
            merged.append(current)
            i += 1
        return merged
