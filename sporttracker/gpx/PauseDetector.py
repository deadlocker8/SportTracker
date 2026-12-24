from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from itertools import pairwise

import flask_babel
from gpxpy.gpx import GPXTrackPoint

from sporttracker.helpers import Helpers


@dataclass
class WorkoutPhase:
    is_pause: bool
    start_time: datetime
    end_time: datetime
    start_distance: float
    distance: float

    def get_duration(self) -> float:
        return (self.end_time - self.start_time).total_seconds()

    def get_duration_formatted(self) -> str:
        return f'{Helpers.format_duration(round(self.get_duration()), include_seconds=True)} h'

    def get_start_time_formatted(self) -> str:
        # gpx timestamps are usually in UTC and are converted to the local time of the server
        return flask_babel.format_time(self.start_time.astimezone(), 'HH:mm', rebase=False)

    def get_end_time_formatted(self) -> str:
        return flask_babel.format_time(self.end_time.astimezone(), 'HH:mm', rebase=False)

    def get_start_distance_formatted(self) -> str:
        return f'{Helpers.format_decimal(self.start_distance / 1000, 1)} km'

    def get_end_distance_formatted(self) -> str:
        return f'{Helpers.format_decimal((self.start_distance + self.distance) / 1000, 1)} km'

    def to_json(self) -> dict:
        return {
            'isPause': self.is_pause,
            'startTime': self.start_time.isoformat(),
            'endTime': self.end_time.isoformat(),
            'durationFormatted': self.get_duration_formatted(),
            'startTimeFormatted': self.get_start_time_formatted(),
            'endTimeFormatted': self.get_end_time_formatted(),
            'startDistanceFormatted': self.get_start_distance_formatted(),
            'endDistanceFormatted': self.get_end_distance_formatted(),
        }


@dataclass
class WorkoutPhases:
    phases: list[WorkoutPhase]

    def get_total_active_duration_formatted(self) -> str:
        total_duration = sum(phase.get_duration() for phase in self.phases if not phase.is_pause)
        return f'{Helpers.format_duration(round(total_duration), include_seconds=True)} h'

    def get_total_pause_duration_formatted(self) -> str:
        total_duration = sum(phase.get_duration() for phase in self.phases if phase.is_pause)
        return f'{Helpers.format_duration(round(total_duration), include_seconds=True)} h'

    def get_number_of_pauses(self) -> int:
        return sum(1 for phase in self.phases if phase.is_pause)

    def to_json(self) -> dict:
        return {
            'totalActiveDurationFormatted': self.get_total_active_duration_formatted(),
            'totalPauseDurationFormatted': self.get_total_pause_duration_formatted(),
            'numberOfPauses': self.get_number_of_pauses(),
            'phases': [phase.to_json() for phase in self.phases],
        }


class PauseDetector:
    """
    Splits the points of a (joined) gpx track into active and pause phases based on their timestamps.

    An interval between two consecutive points is considered a pause if the speed between both points is below
    PAUSE_SPEED_THRESHOLD_KPH. Pauses shorter than PAUSE_MIN_DURATION_SECONDS are treated as active time to suppress
    gps noise. Points without timestamp are ignored.
    """

    PAUSE_SPEED_THRESHOLD_KPH = 1.0
    PAUSE_MIN_DURATION_SECONDS = 15

    def detect(self, points: list[GPXTrackPoint]) -> WorkoutPhases:
        phases = self.__classify_phases([point for point in points if point.time is not None])
        phases = self.__merge_phases(phases)

        for phase in phases:
            if phase.is_pause and phase.get_duration() < self.PAUSE_MIN_DURATION_SECONDS:
                phase.is_pause = False

        return WorkoutPhases(self.__merge_phases(phases))

    def __classify_phases(self, points: list[GPXTrackPoint]) -> list[WorkoutPhase]:
        intervals = []
        total_distance = 0.0

        for previous_point, point in pairwise(points):
            duration_in_seconds = (point.time - previous_point.time).total_seconds()  # type: ignore[operator]
            if duration_in_seconds <= 0:
                continue

            distance = point.distance_2d(previous_point) or 0.0
            speed = distance / duration_in_seconds * 3.6

            intervals.append(
                WorkoutPhase(
                    is_pause=speed < self.PAUSE_SPEED_THRESHOLD_KPH,
                    start_time=previous_point.time,  # type: ignore[arg-type]
                    end_time=point.time,  # type: ignore[arg-type]
                    start_distance=total_distance,
                    distance=distance,
                )
            )
            total_distance += distance

        return intervals

    @staticmethod
    def __merge_phases(phases: list[WorkoutPhase]) -> list[WorkoutPhase]:
        if not phases:
            return []

        merged = [replace(phases[0])]
        for phase in phases[1:]:
            last_phase = merged[-1]
            if last_phase.is_pause == phase.is_pause:
                last_phase.end_time = phase.end_time
                last_phase.distance += phase.distance
                continue

            merged.append(replace(phase))

        return merged
