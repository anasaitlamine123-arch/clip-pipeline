"""Tests for job-code/tools/rights_gate.py. Run: python -m unittest discover -s job-code/tests -v"""
import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rights_gate as rg  # noqa: E402

TODAY = dt.date(2026, 11, 20)
THIRD_URL = "https://www.youtube.com/shorts/AbCdEfGhIjK"
OWN_URL = "https://www.youtube.com/watch?v=OWNvideo1234"
LIC_URL = "https://example.org/clips/licensed-1"
PD_URL = "https://example.org/archive/public-domain-1"
EXC_URL = "https://example.org/clips/exception-1"


def rec(sid, url, category, perms=None, **extra):
    base = {
        "id": sid, "source_url": url, "creator": "c", "rights_holder": "h",
        "category": category, "permissions": perms or {},
        "verified_at": "2026-11-01", "expires_at": None, "attribution_text": None,
        "evidence": ["doc"], "reviewed_by": None,
    }
    base.update(extra)
    return base


def registry(*sources):
    return {"version": 2, "policy": {}, "sources": list(sources)}


ALL_GRANTED = {k: "granted" for k in rg.PERMISSION_KEYS}


class TestDownloadAndOwnership(unittest.TestCase):
    def test_user_owned_source_allowed_for_media_operations(self):
        reg = registry(rec("own", OWN_URL, "USER_OWNED"))
        for op in ("downloading", "extracting_clips", "public_redistribution"):
            self.assertTrue(rg.check(reg, OWN_URL, op, today=TODAY).allowed, op)

    def test_third_party_authorized_download_allowed(self):
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", {"downloading": "granted"}))
        d = rg.check(reg, THIRD_URL, "downloading", today=TODAY)
        self.assertTrue(d.allowed, d.reason)
        self.assertEqual(rg.plan(reg, THIRD_URL, today=TODAY).mode, "download")

    def test_third_party_creator_is_not_rejected_by_itself(self):
        # Valid third-party source with grants must not fail because the creator is not the user.
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", {"viewing": "granted", "downloading": "granted"}))
        self.assertTrue(rg.check(reg, THIRD_URL, "viewing", today=TODAY).allowed)


class TestLicensingAndPublicDomain(unittest.TestCase):
    def test_licensed_edit_and_extract_allowed_when_granted(self):
        perms = {"extracting_clips": "granted", "editing_transforming": "granted"}
        reg = registry(rec("lic", LIC_URL, "LICENSED", perms, attribution_text="Credit: Foo, CC BY 4.0"))
        d = rg.check(reg, LIC_URL, "extracting_clips", today=TODAY)
        self.assertTrue(d.allowed, d.reason)
        self.assertEqual(d.attribution, "Credit: Foo, CC BY 4.0")

    def test_public_domain_allowed(self):
        reg = registry(rec("pd", PD_URL, "PUBLIC_DOMAIN", {"downloading": "granted", "public_redistribution": "granted"}))
        self.assertTrue(rg.check(reg, PD_URL, "public_redistribution", today=TODAY).allowed)


class TestUnknownAndEmpty(unittest.TestCase):
    def test_unknown_rights_block_download_and_extraction(self):
        reg = registry(rec("unk", THIRD_URL, "UNKNOWN", ALL_GRANTED))
        for op in ("downloading", "extracting_clips", "private_analysis"):
            self.assertFalse(rg.check(reg, THIRD_URL, op, today=TODAY).allowed, op)

    def test_empty_registry_means_unknown_not_authorized(self):
        reg = registry()
        self.assertFalse(rg.check(reg, THIRD_URL, "downloading", today=TODAY).allowed)
        self.assertFalse(rg.check(reg, THIRD_URL, "private_analysis", today=TODAY).allowed)

    def test_empty_registry_still_allows_metadata_research(self):
        reg = registry()
        self.assertTrue(rg.check(reg, THIRD_URL, "metadata_research", today=TODAY).allowed)

    def test_unknown_source_plan_falls_back_to_original_replacement(self):
        p = rg.plan(registry(), THIRD_URL, today=TODAY)
        self.assertEqual(p.mode, "original_replacement")
        self.assertFalse(p.download_allowed)
        self.assertFalse(p.analysis_allowed)
        self.assertTrue(p.metadata_allowed)


class TestMissingAndIndependentPermissions(unittest.TestCase):
    def test_missing_permission_key_is_denied(self):
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", {"viewing": "granted"}))
        d = rg.check(reg, THIRD_URL, "downloading", today=TODAY)
        self.assertFalse(d.allowed)
        self.assertIn("not granted", d.reason)

    def test_download_permission_does_not_imply_redistribution(self):
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", {"downloading": "granted", "public_redistribution": "denied"}))
        self.assertTrue(rg.check(reg, THIRD_URL, "downloading", today=TODAY).allowed)
        self.assertFalse(rg.check(reg, THIRD_URL, "public_redistribution", today=TODAY).allowed)

    def test_download_permission_does_not_imply_commercial_use(self):
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", {"downloading": "granted", "commercial_use": "unknown"}))
        self.assertFalse(rg.check(reg, THIRD_URL, "commercial_use", today=TODAY).allowed)

    def test_commercial_use_denied_blocks_monetisation_only(self):
        reg = registry(rec("lic", LIC_URL, "LICENSED", {"public_redistribution": "granted", "commercial_use": "denied"}))
        self.assertTrue(rg.check(reg, LIC_URL, "public_redistribution", today=TODAY).allowed)
        self.assertFalse(rg.check(reg, LIC_URL, "commercial_use", today=TODAY).allowed)


class TestExpiryAndVerification(unittest.TestCase):
    def test_expired_permission_denied(self):
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", {"downloading": "granted"}, expires_at="2026-11-10"))
        d = rg.check(reg, THIRD_URL, "downloading", today=TODAY)
        self.assertFalse(d.allowed)
        self.assertIn("expired", d.reason)

    def test_no_verification_date_denied(self):
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", {"downloading": "granted"}, verified_at=None))
        self.assertFalse(rg.check(reg, THIRD_URL, "downloading", today=TODAY).allowed)


class TestLegalException(unittest.TestCase):
    def test_legal_exception_without_reviewer_denied(self):
        reg = registry(rec("exc", EXC_URL, "LEGAL_EXCEPTION", {"extracting_clips": "granted"}))
        self.assertFalse(rg.check(reg, EXC_URL, "extracting_clips", today=TODAY).allowed)

    def test_legal_exception_with_reviewer_allowed(self):
        reg = registry(rec("exc", EXC_URL, "LEGAL_EXCEPTION", {"extracting_clips": "granted"}, reviewed_by="counsel"))
        self.assertTrue(rg.check(reg, EXC_URL, "extracting_clips", today=TODAY).allowed)


class TestProhibitedAndBypass(unittest.TestCase):
    def test_prohibited_blocks_everything_including_metadata(self):
        reg = registry(rec("bad", THIRD_URL, "PROHIBITED", ALL_GRANTED))
        self.assertFalse(rg.check(reg, THIRD_URL, "metadata_research", today=TODAY).allowed)
        self.assertFalse(rg.check(reg, THIRD_URL, "downloading", today=TODAY).allowed)

    def test_drm_flag_blocks_even_with_grant(self):
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", ALL_GRANTED))
        d = rg.check(reg, THIRD_URL, "downloading", flags=["drm"], today=TODAY)
        self.assertFalse(d.allowed)
        self.assertIn("platform restriction", d.reason)

    def test_access_control_bypass_flag_blocks(self):
        reg = registry(rec("auth", THIRD_URL, "AUTHORIZED", ALL_GRANTED))
        self.assertFalse(rg.check(reg, THIRD_URL, "viewing", flags=["access_control_bypass"], today=TODAY).allowed)

    def test_unknown_operation_rejected(self):
        with self.assertRaises(ValueError):
            rg.check(registry(), THIRD_URL, "monetize_everything", today=TODAY)


class TestUrlMatching(unittest.TestCase):
    def test_shorts_and_watch_urls_match_same_record(self):
        reg = registry(rec("auth", "https://youtu.be/AbCdEfGhIjK", "AUTHORIZED", {"downloading": "granted"}))
        self.assertTrue(rg.check(reg, "https://www.youtube.com/shorts/AbCdEfGhIjK?feature=share", "downloading", today=TODAY).allowed)
        self.assertTrue(rg.check(reg, "https://www.youtube.com/watch?v=AbCdEfGhIjK&t=10", "downloading", today=TODAY).allowed)


class TestRegistryValidation(unittest.TestCase):
    def _write(self, data):
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(data, f)
        f.close()
        return Path(f.name)

    def test_bad_category_rejected(self):
        with self.assertRaises(rg.RegistryError):
            rg.validate_registry(registry(rec("x", THIRD_URL, "FREE_FOR_ALL")))

    def test_bad_permission_value_rejected(self):
        with self.assertRaises(rg.RegistryError):
            rg.validate_registry(registry(rec("x", THIRD_URL, "AUTHORIZED", {"downloading": "yes"})))

    def test_unknown_permission_key_rejected(self):
        with self.assertRaises(rg.RegistryError):
            rg.validate_registry(registry(rec("x", THIRD_URL, "AUTHORIZED", {"stream": "granted"})))

    def test_bad_date_rejected(self):
        with self.assertRaises(rg.RegistryError):
            rg.validate_registry(registry(rec("x", THIRD_URL, "AUTHORIZED", {"downloading": "granted"}, verified_at="20/11/2026")))

    def test_duplicate_id_rejected(self):
        with self.assertRaises(rg.RegistryError):
            rg.validate_registry(registry(rec("x", THIRD_URL, "UNKNOWN"), rec("x", LIC_URL, "UNKNOWN")))

    def test_missing_file_is_empty_registry(self):
        reg = rg.load_registry(Path(tempfile.gettempdir()) / "does-not-exist-rights.json")
        self.assertEqual(reg["sources"], [])

    def test_repo_registry_is_valid(self):
        reg = rg.load_registry(rg.REGISTRY_PATH)
        self.assertEqual(reg["sources"], [])


if __name__ == "__main__":
    unittest.main()
