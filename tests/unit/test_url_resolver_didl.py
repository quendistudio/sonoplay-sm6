"""DIDL metadata for SM6 transcode proxy tracks."""

from unittest.mock import patch

from plex import url_resolver as url_resolver_mod
from plex.url_resolver import build_transcode_track_didl
from tests.fixtures.network import FAKE_HOST_IP
from tests.fixtures.plex_tracks import FAKE_TRACK_KEY_A, hi_res_flac_track


def test_transcode_didl_omits_duration_when_value_is_not_an_int(settings_override, monkeypatch):
    from dotmap import DotMap

    settings = settings_override(audio_transcode_proxy_kbps=320, config_path="config")
    monkeypatch.setattr(url_resolver_mod, "settings", settings)
    track = hi_res_flac_track(duration=DotMap())
    url = f"http://{FAKE_HOST_IP}:32488/player/stream/transcode.mp3?ratingKey={FAKE_TRACK_KEY_A}"
    with patch("plex.mp3_transcode_cache.cache_file_valid", return_value=False):
        didl = build_transcode_track_didl(track, url)
    assert "duration=" not in didl
    assert "size=" not in didl
    assert url in didl


def test_scrub_pms_timeline_params_drops_dotmap_duration():
    from dotmap import DotMap

    from plex.adapters import scrub_pms_timeline_params

    cleaned = scrub_pms_timeline_params(
        {"state": "playing", "duration": DotMap(), "time": 252, "ratingKey": "900001"}
    )
    assert "duration" not in cleaned
    assert cleaned["time"] == 252
    assert cleaned["state"] == "playing"


def test_transcode_didl_includes_duration_and_estimated_size(settings_override, monkeypatch):
    settings = settings_override(audio_transcode_proxy_kbps=320, config_path="config")
    monkeypatch.setattr(url_resolver_mod, "settings", settings)
    track = hi_res_flac_track(duration=180000)
    url = (
        f"http://{FAKE_HOST_IP}:32488/player/stream/transcode.mp3"
        f"?ratingKey={FAKE_TRACK_KEY_A}"
    )
    with patch("plex.mp3_transcode_cache.cache_file_valid", return_value=False):
        didl = build_transcode_track_didl(track, url)
    assert 'duration="0:03:00.000"' in didl
    assert 'size="7200000"' in didl  # 180s @ 320 kbps CBR
    assert url in didl
    assert "audio/mpeg" in didl
