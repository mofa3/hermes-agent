"""Tests for hermes_time — timezone-aware clock helpers."""

import os
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

# Reset module-level cache between tests
import hermes_time


@pytest.fixture(autouse=True)
def _reset_timezone_cache():
    """Each test gets a clean timezone cache."""
    hermes_time._cached_tz = None
    hermes_time._cached_tz_name = None
    hermes_time._cache_resolved = False
    yield
    hermes_time._cached_tz = None
    hermes_time._cached_tz_name = None
    hermes_time._cache_resolved = False


class TestResolveTimezoneName:
    def test_env_var_has_highest_priority(self, monkeypatch):
        monkeypatch.setenv("HERMES_TIMEZONE", "Asia/Tokyo")
        assert hermes_time._resolve_timezone_name() == "Asia/Tokyo"

    def test_env_var_strips_whitespace(self, monkeypatch):
        monkeypatch.setenv("HERMES_TIMEZONE", "  Europe/London  ")
        assert hermes_time._resolve_timezone_name() == "Europe/London"

    def test_empty_env_var_falls_back(self, monkeypatch):
        monkeypatch.setenv("HERMES_TIMEZONE", "")
        result = hermes_time._resolve_timezone_name()
        # Should fall back to config or empty; we can't guarantee config exists
        assert isinstance(result, str)

    def test_returns_empty_when_no_config_present(self, monkeypatch):
        monkeypatch.delenv("HERMES_TIMEZONE", raising=False)
        with patch.object(hermes_time, "get_config_path") as mock_path:
            mock_path.return_value = MagicMock(exists=lambda: False)
            result = hermes_time._resolve_timezone_name()
            assert result == ""


class TestGetZoneinfo:
    def test_valid_timezone_returns_zoneinfo(self):
        from zoneinfo import ZoneInfo
        tz = hermes_time._get_zoneinfo("UTC")
        assert isinstance(tz, ZoneInfo)

    def test_empty_name_returns_none(self):
        assert hermes_time._get_zoneinfo("") is None

    def test_invalid_timezone_returns_none(self):
        assert hermes_time._get_zoneinfo("Mars/Olympus") is None


class TestGetTimezone:
    def test_caches_result(self, monkeypatch):
        monkeypatch.setenv("HERMES_TIMEZONE", "UTC")
        tz1 = hermes_time.get_timezone()
        tz2 = hermes_time.get_timezone()
        assert tz1 is tz2

    def test_returns_none_for_unset_timezone(self, monkeypatch):
        monkeypatch.delenv("HERMES_TIMEZONE", raising=False)
        with patch.object(hermes_time, "get_config_path") as mock_path:
            mock_path.return_value = MagicMock(exists=lambda: False)
            tz = hermes_time.get_timezone()
            assert tz is None


class TestNow:
    def test_returns_timezone_aware_datetime_with_tz_set(self, monkeypatch):
        monkeypatch.setenv("HERMES_TIMEZONE", "UTC")
        dt = hermes_time.now()
        assert isinstance(dt, datetime)
        assert dt.tzinfo is not None

    def test_returns_timezone_aware_datetime_without_tz(self, monkeypatch):
        monkeypatch.delenv("HERMES_TIMEZONE", raising=False)
        with patch.object(hermes_time, "get_config_path") as mock_path:
            mock_path.return_value = MagicMock(exists=lambda: False)
            dt = hermes_time.now()
            assert isinstance(dt, datetime)
            assert dt.tzinfo is not None  # astimezone() ensures tz-aware

    def test_with_utc_timezone(self, monkeypatch):
        monkeypatch.setenv("HERMES_TIMEZONE", "UTC")
        dt = hermes_time.now()
        assert dt.tzinfo is not None
        assert dt.utcoffset().total_seconds() == 0

    def test_with_offset_timezone(self, monkeypatch):
        monkeypatch.setenv("HERMES_TIMEZONE", "Asia/Shanghai")
        dt = hermes_time.now()
        assert dt.tzinfo is not None
        assert dt.utcoffset().total_seconds() == 8 * 3600
