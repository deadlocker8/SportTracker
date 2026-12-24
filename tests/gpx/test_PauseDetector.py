from datetime import UTC, datetime, timedelta

import pytest
from gpxpy.gpx import GPXTrackPoint

from sporttracker.gpx.PauseDetector import PauseDetector

START_TIME = datetime(2026, 12, 24, 10, 0, 0, tzinfo=UTC)

# ~55.6 m per step, which is ~20 km/h with a 10 s interval
LATITUDE_STEP_MOVING = 0.0005


def create_point(latitude: float, seconds_since_start: int | None) -> GPXTrackPoint:
    time = None if seconds_since_start is None else START_TIME + timedelta(seconds=seconds_since_start)
    return GPXTrackPoint(latitude=latitude, longitude=13.0, time=time)


def create_moving_points(start_latitude: float, start_second: int, number_of_points: int) -> list[GPXTrackPoint]:
    return [
        create_point(start_latitude + i * LATITUDE_STEP_MOVING, start_second + i * 10) for i in range(number_of_points)
    ]


class TestPauseDetector:
    def test_detect_no_points_should_return_no_phases(self):
        result = PauseDetector().detect([])

        assert result.phases == []
        assert result.get_total_active_duration_formatted() == '0:00:00 h'
        assert result.get_total_pause_duration_formatted() == '0:00:00 h'
        assert result.get_number_of_pauses() == 0

    def test_detect_only_moving_should_return_single_active_phase(self):
        result = PauseDetector().detect(create_moving_points(52.0, 0, 7))

        assert len(result.phases) == 1
        phase = result.phases[0]
        assert not phase.is_pause
        assert phase.start_time == START_TIME
        assert phase.end_time == START_TIME + timedelta(seconds=60)
        assert phase.start_distance == 0
        assert phase.distance == pytest.approx(6 * 55.6, rel=0.01)
        assert result.get_total_active_duration_formatted() == '0:01:00 h'
        assert result.get_total_pause_duration_formatted() == '0:00:00 h'
        assert result.get_number_of_pauses() == 0

    def test_detect_standing_still_while_recording_should_return_pause(self):
        moving1 = create_moving_points(52.0, 0, 4)  # 0 - 30 s
        standing = [create_point(moving1[-1].latitude, 30 + i * 10) for i in range(1, 7)]  # 40 - 90 s
        moving2 = create_moving_points(moving1[-1].latitude + LATITUDE_STEP_MOVING, 100, 4)  # 100 - 130 s
        result = PauseDetector().detect(moving1 + standing + moving2)

        assert [phase.is_pause for phase in result.phases] == [False, True, False]
        pause = result.phases[1]
        assert pause.start_time == START_TIME + timedelta(seconds=30)
        assert pause.end_time == START_TIME + timedelta(seconds=90)
        assert pause.start_distance == pytest.approx(3 * 55.6, rel=0.01)
        assert pause.distance == 0
        assert result.get_total_active_duration_formatted() == '0:01:10 h'
        assert result.get_total_pause_duration_formatted() == '0:01:00 h'
        assert result.get_number_of_pauses() == 1

    def test_detect_time_gap_with_jump_to_other_position_should_be_active(self):
        moving1 = create_moving_points(52.0, 0, 4)  # 0 - 30 s
        moving2 = create_moving_points(52.1, 90, 4)  # ~11 km away, 60 s later

        result = PauseDetector().detect(moving1 + moving2)

        assert len(result.phases) == 1
        assert not result.phases[0].is_pause
        assert result.phases[0].distance > 10000

    def test_detect_short_pause_should_be_treated_as_active(self):
        moving1 = create_moving_points(52.0, 0, 4)  # 0 - 30 s
        standing = [create_point(moving1[-1].latitude, 40)]  # 10 s standing still
        moving2 = create_moving_points(moving1[-1].latitude + LATITUDE_STEP_MOVING, 50, 4)
        result = PauseDetector().detect(moving1 + standing + moving2)

        assert len(result.phases) == 1
        assert not result.phases[0].is_pause
        assert result.get_total_active_duration_formatted() == '0:01:20 h'

    def test_detect_points_without_timestamps_are_ignored(self):
        points = create_moving_points(52.0, 0, 4)
        points.insert(2, create_point(52.5, None))
        result = PauseDetector().detect(points)

        assert len(result.phases) == 1
        assert result.phases[0].distance == pytest.approx(3 * 55.6, rel=0.01)

    def test_to_json(self, app):
        moving1 = create_moving_points(52.0, 0, 4)
        moving2 = create_moving_points(moving1[-1].latitude, 330, 4)

        with app.test_request_context():
            result = PauseDetector().detect(moving1 + moving2).to_json()

        # clock times are converted to the local time of the machine running the tests
        expected_start_time = (START_TIME + timedelta(seconds=30)).astimezone().strftime('%H:%M')
        expected_end_time = (START_TIME + timedelta(seconds=330)).astimezone().strftime('%H:%M')

        assert result['totalActiveDurationFormatted'] == '0:01:00 h'
        assert result['totalPauseDurationFormatted'] == '0:05:00 h'
        assert result['numberOfPauses'] == 1
        assert len(result['phases']) == 3
        assert result['phases'][1] == {
            'isPause': True,
            'startTime': '2026-12-24T10:00:30+00:00',
            'endTime': '2026-12-24T10:05:30+00:00',
            'durationFormatted': '0:05:00 h',
            'startTimeFormatted': expected_start_time,
            'endTimeFormatted': expected_end_time,
            'startDistanceFormatted': '0.2 km',
            'endDistanceFormatted': '0.2 km',
        }
        assert result['phases'][2]['startDistanceFormatted'] == '0.2 km'
        assert result['phases'][2]['endDistanceFormatted'] == '0.3 km'
