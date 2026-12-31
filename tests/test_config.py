import logging
import os
import unittest
from unittest import mock

from config import ConfigError, _parse_base_url, _parse_machine_name, load_config, parse_log_level


class ParseMachineNameTest(unittest.TestCase):
    def test_accepts_lowercase_digits_underscore(self):
        self.assertEqual(_parse_machine_name("X", "field_pdf_2"), "field_pdf_2")

    def test_accepts_32_characters(self):
        self.assertEqual(_parse_machine_name("X", "a" * 32), "a" * 32)

    def test_rejects_invalid_values(self):
        invalid_values = ["", "a" * 33, "Field_pdf", "field-pdf", "café", "字段", "field pdf",
                          "field\n", "../node", "x/y", "٣"]
        for value in invalid_values:
            with self.subTest(value=value), self.assertRaises(ConfigError):
                _parse_machine_name("X", value)


class ParseLogLevelTest(unittest.TestCase):
    def test_accepts_known_names_any_case(self):
        self.assertEqual(parse_log_level("debug"), logging.DEBUG)
        self.assertEqual(parse_log_level(" WARNING "), logging.WARNING)

    def test_rejects_unknown_names(self):
        for value in ["verbose", "", "10", "WARN", "NOTSET"]:
            with self.subTest(value=value), self.assertRaises(ConfigError):
                parse_log_level(value)


class ParseBaseUrlTest(unittest.TestCase):
    def test_rejects_query_and_fragment(self):
        for value in ["https://example.com?tenant=x", "https://example.com/#section"]:
            with self.subTest(value=value), self.assertRaises(ConfigError):
                _parse_base_url(value)

    def test_rejects_malformed_host_or_port(self):
        for value in ["https://[bad", "https://example.com:abc", "https://example.com:99999", "https://:443",
                      "https://", "http://example.com"]:
            with self.subTest(value=value), self.assertRaises(ConfigError):
                _parse_base_url(value)

    def test_accepts_port_and_path(self):
        self.assertEqual(_parse_base_url("https://example.com:8443/drupal/"), "https://example.com:8443/drupal")


class LoadConfigTest(unittest.TestCase):
    ENV = {
        "DRUPAL_BASE_URL": "https://example.com",
        "DRUPAL_USER": "user",
        "DRUPAL_PASSWORD": " secret ",
        "DRUPAL_NODE_TYPE": "page",
        "DRUPAL_NODE_ID": "1",
        "DRUPAL_FILE_FIELD": "field_pdf",
    }

    def test_preserves_password_whitespace(self):
        with mock.patch.dict(os.environ, self.ENV, clear=True):
            self.assertEqual(load_config().password, " secret ")

    def test_accepts_latin1_password(self):
        with mock.patch.dict(os.environ, {**self.ENV, "DRUPAL_PASSWORD": "café"}, clear=True):
            self.assertEqual(load_config().password, "café")

    def test_rejects_unencodable_credentials_without_echoing_them(self):
        for name in ["DRUPAL_USER", "DRUPAL_PASSWORD"]:
            with self.subTest(name=name), mock.patch.dict(os.environ, {**self.ENV, name: "hunter密"}, clear=True):
                with self.assertRaisesRegex(ConfigError, name) as context:
                    load_config()
                self.assertNotIn("hunter", str(context.exception))
                self.assertNotIn("密", str(context.exception))


if __name__ == "__main__":
    unittest.main()
