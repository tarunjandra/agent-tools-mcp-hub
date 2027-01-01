import io
import json
import time
import unittest
from unittest.mock import patch

from tool import USDC, run_tool


def token(name):
    chain, address = USDC[name]
    return {"chainId": chain, "address": address, "decimals": 6}


@patch("tool.urlopen")
class BridgeTests(unittest.TestCase):
    def test_exact_input_and_separate_fees(self, send):
        quote = {
            "source": token("base"), "destination": token("solana"),
            "amount": "100000001", "outAmount": "99876543", "minOut": "99000000",
            "submitted": False, "reviewUrl": "/bridge/base/usdc/solana/usdc/",
            "provider": "example", "expiresAt": time.time_ns() // 1_000_000 + 30_000, "fee": {"bps": 40},
            "additionalSourceFee": {"symbol": "ETH", "amount": "1000", "decimals": 18},
        }
        send.return_value = io.BytesIO(json.dumps({"state": "available", "data": quote}).encode())
        data = run_tool("base", "solana", "100.000001")["data"]
        request = send.call_args.args[0]
        self.assertEqual(request.full_url, "https://www.bitpont.com/api/v1/agent/bridge/quote")
        self.assertEqual(json.loads(request.data)["amount"], "100000001")
        self.assertEqual(data["estimated_usdc"], "99.876543")
        self.assertEqual(data["minimum_usdc"], "99.000000")
        self.assertEqual(data["expires_at_ms"], quote["expiresAt"])
        self.assertEqual(data["additional_source_fee"], quote["additionalSourceFee"])
        self.assertEqual(data["review_url"], "https://www.bitpont.com/bridge/base/usdc/solana/usdc/#bridgeTicket")

    def test_rejects_stale_or_inconsistent_previews(self, send):
        now = time.time_ns() // 1_000_000
        quote = {
            "source": token("base"), "destination": token("solana"),
            "amount": "20000000", "outAmount": "19900000", "minOut": "19800000",
            "submitted": False, "reviewUrl": "/bridge/base/usdc/solana/usdc/",
            "provider": "example", "expiresAt": now + 30_000,
        }
        for change in ({"expiresAt": now - 1}, {"expiresAt": None},
                       {"expiresAt": str(now + 30_000)}, {"minOut": "19900001"}):
            with self.subTest(change=change):
                body = {"state": "available", "data": {**quote, **change}}
                send.return_value = io.BytesIO(json.dumps(body).encode())
                self.assertFalse(run_tool("base", "solana", "20")["success"])

    def test_invalid_inputs_stay_local(self, send):
        for amount in ("0", "0.0000001", "1e10", -3, 0.1, None):
            self.assertFalse(run_tool("base", "solana", amount)["success"])
        for dst in ("base", "unknown", []):
            self.assertFalse(run_tool("base", dst, "25")["success"])
        send.assert_not_called()

    def test_missing_or_unexpected_results(self, send):
        for body in (b"{}", b"unavailable", b'{"state":"available","data":{"submitted":true}}'):
            send.return_value = io.BytesIO(body)
            self.assertFalse(run_tool("base", "solana", "20")["success"])
        send.side_effect = TimeoutError
        self.assertFalse(run_tool("base", "solana", "20")["success"])
