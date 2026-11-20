"""Tests du factory. Exécution : python -m unittest discover -s tests -v (aucune dépendance, aucun réseau)."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from factory import cli, config as cfg  # noqa: E402
from factory.discovery import DiscoveryError, discover_channel, parse_listing, uploads_playlist_url  # noqa: E402
from factory.history import History  # noqa: E402
from factory.platforms import detect  # noqa: E402
from factory.publishing import publish_gate  # noqa: E402
from factory.rights import classify  # noqa: E402

VALID_ID = "UCiqwtYd7L72hpsLVSa9NqIQ"


class PlatformTests(unittest.TestCase):
    def test_youtube_forms(self):
        self.assertEqual(detect("https://www.youtube.com/watch?v=NrF4mkTmuTU&t=10s"), ("youtube", "NrF4mkTmuTU"))
        self.assertEqual(detect("https://youtu.be/NrF4mkTmuTU"), ("youtube", "NrF4mkTmuTU"))
        self.assertEqual(detect("https://www.youtube.com/shorts/NrF4mkTmuTU"), ("youtube", "NrF4mkTmuTU"))

    def test_tiktok_and_instagram(self):
        self.assertEqual(detect("https://www.tiktok.com/@alex.prompt/video/7709855690537372960"),
                         ("tiktok", "7709855690537372960"))
        self.assertEqual(detect("https://www.instagram.com/reel/Cabc123_-/"), ("instagram", "Cabc123_-"))

    def test_unknown_and_broken(self):
        self.assertEqual(detect("https://example.com/video/1"), ("unknown", None))
        self.assertEqual(detect("https://www.youtube.com/watch"), ("youtube", None))
        self.assertEqual(detect("not a url"), ("unknown", None))


class RightsTests(unittest.TestCase):
    def test_empty_registry_is_unknown_not_authorized(self):
        d = classify("youtube", "NrF4mkTmuTU", {})
        self.assertEqual(d["class"], "UNKNOWN")
        self.assertTrue(d["permissions"]["view"])
        self.assertFalse(d["permissions"]["download"])
        self.assertFalse(d["permissions"]["publish"])

    def test_authorized_without_evidence_becomes_unknown(self):
        reg = {"youtube:abc": {"key": "youtube:abc", "class": "AUTHORIZED",
                               "permissions": {"download": True, "publish": True}, "evidence": ""}}
        d = classify("youtube", "abc", reg)
        self.assertEqual(d["class"], "UNKNOWN")
        self.assertFalse(d["permissions"]["download"])

    def test_authorized_with_evidence_grants_only_listed_permissions(self):
        reg = {"youtube:abc": {"key": "youtube:abc", "class": "AUTHORIZED",
                               "permissions": {"download": True}, "evidence": "email du 2026-11-20"}}
        d = classify("youtube", "abc", reg)
        self.assertTrue(d["permissions"]["download"])
        self.assertFalse(d["permissions"]["publish"])

    def test_prohibited_blocks_everything(self):
        reg = {"youtube:abc": {"key": "youtube:abc", "class": "PROHIBITED", "evidence": "refus"}}
        d = classify("youtube", "abc", reg, channel_ownership="USER_OWNED")
        self.assertFalse(any(d["permissions"].values()))

    def test_user_owned_channel_allows_publish_without_entry(self):
        d = classify("youtube", "abc", {}, channel_ownership="USER_OWNED")
        self.assertEqual(d["class"], "USER_OWNED")
        self.assertTrue(d["permissions"]["publish"])

    def test_missing_video_id_is_unknown(self):
        self.assertEqual(classify("youtube", None, {})["class"], "UNKNOWN")


class ConfigTests(unittest.TestCase):
    def test_repo_channel_config_is_valid(self):
        channels = cfg.load_channels(ROOT / "config" / "channels.json")
        self.assertEqual(len(channels), 5)
        self.assertEqual(len(cfg.enabled_channels(channels)), 1)

    def test_bad_channel_id_rejected(self):
        with self.assertRaises(cfg.ConfigError):
            cfg.validate_channels([{"key": "a", "channel_id": "pas-un-id", "enabled": False}])

    def test_enabled_placeholder_rejected(self):
        with self.assertRaises(cfg.ConfigError):
            cfg.validate_channels([{"key": "a", "channel_id": None, "enabled": True}])

    def test_duplicate_key_rejected(self):
        with self.assertRaises(cfg.ConfigError):
            cfg.validate_channels([{"key": "a", "channel_id": None}, {"key": "a", "channel_id": None}])


class DiscoveryTests(unittest.TestCase):
    def test_parse_listing_skips_na_and_bad_lines(self):
        text = "abc\tTitre A\t62\t1000\nNA\tx\t1\t2\nbroken line\n"
        videos = parse_listing(text)
        self.assertEqual(videos, [{"id": "abc", "title": "Titre A", "duration": 62, "views": 1000}])

    def test_uploads_playlist_derivation(self):
        self.assertEqual(uploads_playlist_url(VALID_ID),
                         "https://www.youtube.com/playlist?list=UUiqwtYd7L72hpsLVSa9NqIQ")

    def test_discover_uses_injected_runner_and_reports_failure(self):
        ok = SimpleNamespace(returncode=0, stdout="abc\tT\t10\t5\n", stderr="")
        self.assertEqual(len(discover_channel(VALID_ID, 5, 30, runner=lambda *a, **k: ok)), 1)
        bad = SimpleNamespace(returncode=1, stdout="", stderr="erreur")
        with self.assertRaises(DiscoveryError):
            discover_channel(VALID_ID, 5, 30, runner=lambda *a, **k: bad)


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_record_save_reload_and_atomic_file(self):
        path = self.tmp / "processed.json"
        h = History(path)
        h.record("youtube:abc", channel="channel_01", status="ready_for_download")
        h.save()
        self.assertFalse((self.tmp / "processed.json.tmp").exists())
        again = History(path)
        self.assertTrue(again.seen("youtube:abc"))
        self.assertEqual(again.status("youtube:abc"), "ready_for_download")
        self.assertEqual(dict(again.counts_by_channel()["channel_01"]), {"ready_for_download": 1})


class PublishGateTests(unittest.TestCase):
    def test_disabled_by_default(self):
        rights = {"class": "USER_OWNED", "permissions": {"publish": True}}
        allowed, _ = publish_gate(rights, None)
        self.assertFalse(allowed)

    def test_needs_explicit_written_authorization(self):
        rights = {"class": "USER_OWNED", "permissions": {"publish": True}}
        self.assertFalse(publish_gate(rights, {"auto_publish_authorized": "yes"})[0])
        self.assertTrue(publish_gate(rights, {"auto_publish_authorized": True})[0])

    def test_rights_still_required(self):
        rights = {"class": "UNKNOWN", "permissions": {"publish": False}}
        self.assertFalse(publish_gate(rights, {"auto_publish_authorized": True})[0])


class RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.config_dir = self.tmp / "config"
        self.config_dir.mkdir()
        channels = {"channels": [
            {"key": "channel_01", "name": "A", "channel_id": VALID_ID, "ownership": "USER_OWNED", "enabled": True},
            {"key": "channel_02", "name": "B", "channel_id": "UC" + "b" * 22, "ownership": "UNKNOWN", "enabled": True},
            {"key": "channel_03", "name": "PLACEHOLDER", "channel_id": None, "ownership": "UNKNOWN", "enabled": False},
        ]}
        (self.config_dir / "channels.json").write_text(json.dumps(channels), encoding="utf-8")
        self.paths = cli.Paths(config_dir=self.config_dir, queue_dir=self.tmp / "queue")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_run_dedupes_across_channels_and_second_run_skips_known(self):
        listings = {VALID_ID: [{"id": "v1", "title": "x", "duration": 1, "views": 1}],
                    "UC" + "b" * 22: [{"id": "v1", "title": "x", "duration": 1, "views": 1},
                                      {"id": "v2", "title": "y", "duration": 1, "views": 1}]}
        fetch = lambda cid, n, t: listings[cid]  # noqa: E731
        first = cli.run(self.paths, fetch=fetch)
        keys = [v["key"] for v in first["new_videos"]]
        self.assertEqual(sorted(keys), ["youtube:v1", "youtube:v2"])
        self.assertEqual(first["new_videos"][0]["status"], "ready_for_download")  # v1 chaîne USER_OWNED
        second = cli.run(self.paths, fetch=fetch)
        self.assertEqual(second["new_videos"], [])

    def test_one_failing_channel_does_not_stop_others(self):
        def fetch(cid, n, t):
            if cid == VALID_ID:
                raise DiscoveryError("réseau coupé")
            return [{"id": "v9", "title": "z", "duration": 1, "views": 1}]
        report = cli.run(self.paths, fetch=fetch)
        self.assertEqual(len(report["errors"]), 1)
        self.assertEqual(len(report["new_videos"]), 1)
        self.assertEqual(report["new_videos"][0]["status"], "blocked_rights")

    def test_process_keeps_channel_ownership_of_known_video(self):
        cli.run(self.paths, fetch=lambda cid, n, t: [{"id": "own1", "title": "t", "duration": 1, "views": 1}]
                if cid == VALID_ID else [])
        result = cli.process("https://youtu.be/own1", self.paths)
        self.assertEqual(result["rights"]["class"], "USER_OWNED")
        self.assertEqual(result["status"], "ready_for_download")
        self.assertEqual(History(self.paths.history).status("youtube:own1"), "ready_for_download")

    def test_process_unknown_source_downloads_nothing(self):
        result = cli.process("https://www.youtube.com/watch?v=abcdefghijk", self.paths)
        self.assertEqual(result["status"], "blocked_rights")
        self.assertFalse(result["publish_allowed"])


if __name__ == "__main__":
    unittest.main()
