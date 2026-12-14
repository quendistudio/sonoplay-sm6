import threading

from plex.dlna_stream_cache import StreamCacheEntry
from plex.url_resolver import UrlResolver
from tests.fixtures.network import FAKE_HOST_IP

_LOOKUPS = 5000
_STABLE_URL = "http://x/199"
_STABLE_KEY = "199"


def test_rating_key_lookup_survives_concurrent_cache_writes():
    resolver = UrlResolver(f"http://{FAKE_HOST_IP}:32469/DeviceDescription.xml")
    for i in range(200):
        resolver._cache[str(i)] = StreamCacheEntry(url=f"http://x/{i}", object_id=str(i))

    errors: list[BaseException] = []
    found: list[str | None] = []

    def reader() -> None:
        try:
            for _ in range(_LOOKUPS):
                found.append(resolver.rating_key_from_dlna_cache_only(_STABLE_URL))
        except Exception as exc:
            errors.append(exc)

    def writer() -> None:
        for i in range(200, 200 + _LOOKUPS):
            resolver._cache[str(i)] = StreamCacheEntry(url=f"http://x/{i}", object_id=str(i))

    reader_thread = threading.Thread(target=reader)
    writer_thread = threading.Thread(target=writer)
    reader_thread.start()
    writer_thread.start()
    reader_thread.join()
    writer_thread.join()

    assert errors == []
    assert found == [_STABLE_KEY] * _LOOKUPS
