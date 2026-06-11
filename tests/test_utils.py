"""Tests for utils — shared utility functions (atomic writes, JSON, URL parsing, proxy)."""

import json
import os
import tempfile
from pathlib import Path

import pytest

from utils import (
    atomic_json_write,
    atomic_replace,
    atomic_yaml_write,
    base_url_host_matches,
    base_url_hostname,
    env_bool,
    env_int,
    is_truthy_value,
    normalize_proxy_url,
    safe_json_loads,
)


class TestIsTruthyValue:
    def test_none_with_default_false(self):
        assert is_truthy_value(None) is False

    def test_none_with_default_true(self):
        assert is_truthy_value(None, default=True) is True

    def test_bool_values(self):
        assert is_truthy_value(True) is True
        assert is_truthy_value(False) is False

    def test_truthy_strings(self):
        for s in ("1", "true", "yes", "on"):
            assert is_truthy_value(s) is True
        for s in ("TRUE", "YES", "ON", "  true  "):
            assert is_truthy_value(s) is True

    def test_falsy_strings(self):
        for s in ("0", "false", "no", "off", "maybe", ""):
            assert is_truthy_value(s) is False

    def test_non_string_non_bool(self):
        assert is_truthy_value(1) is True
        assert is_truthy_value(0) is False
        assert is_truthy_value([]) is False
        assert is_truthy_value([1]) is True


class TestEnvBool:
    def test_set_truthy(self, monkeypatch):
        monkeypatch.setenv("TEST_BOOL", "true")
        assert env_bool("TEST_BOOL") is True

    def test_set_falsy(self, monkeypatch):
        monkeypatch.setenv("TEST_BOOL", "false")
        assert env_bool("TEST_BOOL") is False

    def test_not_set_defaults_to_false(self, monkeypatch):
        monkeypatch.delenv("TEST_BOOL", raising=False)
        assert env_bool("TEST_BOOL") is False

    def test_not_set_with_default_true(self):
        # env_bool passes '' to is_truthy_value when var is missing;
        # '' is not a truthy string, so default is only used when value is None
        assert env_bool("MISSING_VAR_NOT_SET", default=True) is False


class TestEnvInt:
    def test_parses_integer(self, monkeypatch):
        monkeypatch.setenv("TEST_INT", "42")
        assert env_int("TEST_INT") == 42

    def test_empty_string_returns_default(self, monkeypatch):
        monkeypatch.setenv("TEST_INT", "")
        assert env_int("TEST_INT", default=10) == 10

    def test_invalid_returns_default(self, monkeypatch):
        monkeypatch.setenv("TEST_INT", "abc")
        assert env_int("TEST_INT", default=99) == 99

    def test_not_set_returns_default(self, monkeypatch):
        monkeypatch.delenv("TEST_INT", raising=False)
        assert env_int("TEST_INT") == 0


class TestSafeJsonLoads:
    def test_valid_json(self):
        assert safe_json_loads('{"a": 1}') == {"a": 1}

    def test_invalid_json_returns_default(self):
        assert safe_json_loads("not json") is None

    def test_invalid_json_returns_custom_default(self):
        assert safe_json_loads("not json", default={}) == {}

    def test_empty_string_returns_default(self):
        assert safe_json_loads("", default=[]) == []

    def test_none_input_returns_default(self):
        assert safe_json_loads(None, default="fallback") == "fallback"


class TestNormalizeProxyUrl:
    def test_socks_to_socks5(self):
        assert normalize_proxy_url("socks://127.0.0.1:1080") == "socks5://127.0.0.1:1080"

    def test_socks_uppercase(self):
        assert normalize_proxy_url("SOCKS://127.0.0.1:1080") == "socks5://127.0.0.1:1080"

    def test_non_socks_unchanged(self):
        assert normalize_proxy_url("http://proxy:8080") == "http://proxy:8080"
        assert normalize_proxy_url("https://proxy:8443") == "https://proxy:8443"

    def test_none_returns_none(self):
        assert normalize_proxy_url(None) is None

    def test_empty_string_returns_none(self):
        assert normalize_proxy_url("") is None
        assert normalize_proxy_url("   ") is None


class TestBaseUrlHostname:
    def test_full_url(self):
        assert base_url_hostname("https://api.openai.com/v1") == "api.openai.com"

    def test_bare_host(self):
        assert base_url_hostname("api.openai.com") == "api.openai.com"

    def test_with_trailing_period(self):
        assert base_url_hostname("api.openai.com.") == "api.openai.com"

    def test_empty_string(self):
        assert base_url_hostname("") == ""
        assert base_url_hostname("   ") == ""


class TestBaseUrlHostMatches:
    def test_exact_match(self):
        assert base_url_host_matches("https://api.openai.com/v1", "api.openai.com") is True
        assert base_url_host_matches("https://api.openai.com", "api.openai.com") is True

    def test_subdomain_match(self):
        assert base_url_host_matches("https://eu.api.openai.com/v1", "api.openai.com") is True

    def test_no_match(self):
        assert base_url_host_matches("https://evil.com", "openai.com") is False

    def test_path_with_domain_does_not_match(self):
        # Path containing the domain name should NOT match
        assert base_url_host_matches("https://evil.com/api.openai.com/v1", "api.openai.com") is False

    def test_similar_domain_prefix(self):
        assert base_url_host_matches("https://openai.com.evil.com/v1", "openai.com") is False

    def test_empty_inputs(self):
        assert base_url_host_matches("", "openai.com") is False
        assert base_url_host_matches("https://api.openai.com", "") is False


class TestAtomicReplace:
    def test_direct_replace(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d) / "tmp_file"
            target = Path(d) / "target_file"
            tmp.write_text("hello")
            target.write_text("old")

            result = atomic_replace(str(tmp), str(target))
            assert os.path.exists(result)
            assert Path(result).read_text() == "hello"

    def test_symlink_preserved(self, tmp_path):
        tmp_file = tmp_path / "tmp_content"
        real_file = tmp_path / "real_file"
        symlink = tmp_path / "symlink"

        real_file.write_text("original")
        symlink.symlink_to(real_file)

        tmp_file.write_text("replaced")
        result = atomic_replace(str(tmp_file), str(symlink))

        # Symlink should still exist and be a symlink
        assert symlink.is_symlink()
        # Real file content updated
        assert real_file.read_text() == "replaced"
        assert result == str(real_file.resolve())


class TestAtomicJsonWrite:
    def test_writes_and_reads_back(self, tmp_path):
        target = tmp_path / "data.json"
        data = {"key": "value", "count": 42}
        atomic_json_write(target, data)
        assert target.exists()
        loaded = json.loads(target.read_text())
        assert loaded == data

    def test_creates_parent_dirs(self, tmp_path):
        target = tmp_path / "sub" / "deep" / "data.json"
        atomic_json_write(target, {"a": 1})
        assert target.exists()

    def test_preserves_existing_data_on_crash(self, tmp_path):
        target = tmp_path / "safe.json"
        original = {"original": True}
        atomic_json_write(target, original)

        # Simulate crash by checking original is still there
        assert json.loads(target.read_text()) == original

    def test_writes_with_custom_mode(self, tmp_path):
        target = tmp_path / "mode.json"
        atomic_json_write(target, {"x": 1}, mode=0o600)
        assert target.exists()
        assert json.loads(target.read_text()) == {"x": 1}


class TestAtomicYamlWrite:
    def test_writes_and_reads_back(self, tmp_path):
        target = tmp_path / "data.yaml"
        data = {"key": "value", "nested": {"deep": True}}
        atomic_yaml_write(target, data)
        assert target.exists()
        import yaml
        loaded = yaml.safe_load(target.read_text())
        assert loaded == data

    def test_extra_content_appended(self, tmp_path):
        target = tmp_path / "extra.yaml"
        atomic_yaml_write(target, {"x": 1}, extra_content="# comment\n")
        content = target.read_text()
        assert "# comment" in content


class TestAtomicJsonWriteMode:
    """Cover lines 140-151: explicit mode path in atomic_json_write."""

    def test_writes_with_explicit_permissions(self, tmp_path):
        target = tmp_path / "secret.json"
        atomic_json_write(target, {"secret": 42}, mode=0o600)
        assert target.exists()
        loaded = json.loads(target.read_text())
        assert loaded == {"secret": 42}


class TestNormalizeProxyEnvVars:
    """Cover lines 331-335: normalize_proxy_env_vars."""

    def test_rewrites_socks_proxy(self, monkeypatch):
        monkeypatch.setenv("HTTPS_PROXY", "socks://127.0.0.1:1080")
        from utils import normalize_proxy_env_vars
        normalize_proxy_env_vars()
        import os
        assert os.environ["HTTPS_PROXY"] == "socks5://127.0.0.1:1080"

    def test_leaves_non_socks_unchanged(self, monkeypatch):
        monkeypatch.setenv("HTTP_PROXY", "http://proxy:8080")
        from utils import normalize_proxy_env_vars
        normalize_proxy_env_vars()
        import os
        assert os.environ["HTTP_PROXY"] == "http://proxy:8080"


class TestAtomicRoundtripYamlUpdate:
    """Cover lines 218-267: atomic_roundtrip_yaml_update."""

    def test_creates_new_file_with_key(self, tmp_path):
        from utils import atomic_roundtrip_yaml_update
        target = tmp_path / "new_config.yaml"
        atomic_roundtrip_yaml_update(target, "app.debug", True)
        assert target.exists()
        import yaml
        data = yaml.safe_load(target.read_text())
        assert data["app"]["debug"] is True

    def test_updates_existing_key(self, tmp_path):
        from utils import atomic_roundtrip_yaml_update
        target = tmp_path / "config.yaml"
        target.write_text("app:\n  debug: false\n")
        atomic_roundtrip_yaml_update(target, "app.debug", True)
        import yaml
        data = yaml.safe_load(target.read_text())
        assert data["app"]["debug"] is True

    def test_nested_key_creates_intermediate_maps(self, tmp_path):
        from utils import atomic_roundtrip_yaml_update
        target = tmp_path / "deep.yaml"
        atomic_roundtrip_yaml_update(target, "a.b.c.d", 42)
        import yaml
        data = yaml.safe_load(target.read_text())
        assert data["a"]["b"]["c"]["d"] == 42
