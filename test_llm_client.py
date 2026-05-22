"""
llm_client.py 单元测试
不调用真实 API，只验证：构造、占位符兜底。
"""

import unittest
from unittest.mock import patch, MagicMock

from llm_client import LLMClient, FALLBACK_OUTPUT


class LLMClientTest(unittest.TestCase):
    def test_missing_api_key_raises(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(ValueError):
                LLMClient()

    def test_success_path_returns_stripped(self):
        client = LLMClient(api_key="fake-key")
        fake_text = MagicMock()
        fake_text.text = "  你好  "
        fake_resp = MagicMock()
        fake_resp.content = [fake_text]
        with patch.object(client.client.messages, "create", return_value=fake_resp):
            out = client.call("sys", "user")
        self.assertEqual(out, "你好")

    def test_failure_returns_fallback(self):
        client = LLMClient(api_key="fake-key")
        with patch.object(client.client.messages, "create", side_effect=RuntimeError("boom")):
            with patch("time.sleep"):  # 跳过退避
                out = client.call("sys", "user")
        self.assertEqual(out, FALLBACK_OUTPUT)

    def test_retry_then_success(self):
        client = LLMClient(api_key="fake-key")
        fake_text = MagicMock()
        fake_text.text = "ok"
        fake_resp = MagicMock()
        fake_resp.content = [fake_text]
        call_results = [RuntimeError("first fail"), fake_resp]

        def side_effect(*args, **kwargs):
            r = call_results.pop(0)
            if isinstance(r, Exception):
                raise r
            return r

        with patch.object(client.client.messages, "create", side_effect=side_effect):
            with patch("time.sleep"):
                out = client.call("sys", "user")
        self.assertEqual(out, "ok")


if __name__ == "__main__":
    unittest.main()
