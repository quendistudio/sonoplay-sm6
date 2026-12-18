"""Plex timeline position while the playback clock is armed."""

import time

from plex.adapters import DlnaState, timeline_poll_hold_seconds


def _armed_clock(*, age_s: float) -> DlnaState:
    state = DlnaState.__new__(DlnaState)
    state._elapsed = 0
    state._elapsed_anchor_ms = 0
    state._elapsed_anchor_mono = time.monotonic() - age_s
    state._elapsed_assume_active = True
    state._current_track_duration = None
    state._changed_state = None
    return state


def test_reltime_behind_does_not_rewind_the_armed_clock() -> None:
    state = _armed_clock(age_s=3.0)
    before = state.live_elapsed_ms()
    assert before >= 2500
    state._resync_elapsed_from_sm6(0)
    assert state.live_elapsed_ms() >= before


def test_reltime_updates_position_when_the_clock_is_disarmed() -> None:
    state = _armed_clock(age_s=0.0)
    state._elapsed_assume_active = False
    state._resync_elapsed_from_sm6(4000)
    assert state.elapsed == 4000
    assert state.live_elapsed_ms() == 4000


def test_playing_poll_hold_is_the_push_interval() -> None:
    assert timeline_poll_hold_seconds(playing=True) == 1.0
    assert timeline_poll_hold_seconds(playing=False) == 5.0

