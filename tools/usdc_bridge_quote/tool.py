"""Wallet-free, read-only USDC transfer previews via deBridge."""

import json
import re
import time
from urllib.request import Request, urlopen

HOST = "https://www.bitpont.com"
USDC = {
    "base": ("evm:8453", "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"),
    "solana": ("solana:mainnet", "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"),
    "arbitrum": ("evm:42161", "0xaf88d065e77c8cc2239327c5edb3a432268e5831"),
    "ethereum": ("evm:1", "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48"),
    "avalanche": ("evm:43114", "0xb97ef9ef8734c71904d8002f8b6bc66dd9c48a6e"),
    "polygon": ("evm:137", "0x3c499c542cef5e3811e1192ce70d8cc03d5c3359"),
}


def _usdc(units):
    if not isinstance(units, str) or not re.fullmatch(r"[1-9][0-9]{0,23}", units):
        raise ValueError("Invalid USDC output")
    whole, fraction = divmod(int(units), 1_000_000)
    return f"{whole}.{fraction:06}"


def run_tool(source: str, destination: str, amount: str) -> dict:
    """Preview a bridge from a decimal USDC amount, without signing or sending."""
    if not all(isinstance(s, str) and s in USDC for s in (source, destination)) or source == destination:
        return {"success": False, "error": "Select two different supported networks."}
    if not isinstance(amount, str) or not re.fullmatch(r"[0-9]{1,12}(\.[0-9]{1,6})?", amount):
        return {"success": False, "error": "Use a USDC string with up to six decimal places."}

    whole, _, fraction = amount.partition(".")
    units = str(int(whole + fraction.ljust(6, "0")))
    if units == "0":
        return {"success": False, "error": "Amount must be positive."}

    src, dst = USDC[source], USDC[destination]
    payload = {
        "sourceChain": src[0], "from": src[1],
        "destinationChain": dst[0], "to": dst[1],
        "amount": units, "slippageBps": 50,
    }
    request = Request(
        HOST + "/api/v1/agent/bridge/quote",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "usdc-bridge-quote/1.0"},
    )
    path = f"/bridge/{source}/usdc/{destination}/usdc/"
    try:
        with urlopen(request, timeout=15) as response:
            result = json.load(response)
        quote = result["data"]
        if (result["state"] != "available" or quote["submitted"] is not False
                or quote["amount"] != units or quote["reviewUrl"] != path):
            raise ValueError("No matching preview")
        for token, expected in ((quote["source"], src), (quote["destination"], dst)):
            if (token["chainId"], token["address"]) != expected or token["decimals"] != 6:
                raise ValueError("Unexpected token")
        expiry = quote["expiresAt"]
        if type(expiry) is not int or expiry <= time.time_ns() // 1_000_000:
            raise ValueError("Invalid or expired preview")
        estimated = _usdc(quote["outAmount"])
        minimum = _usdc(quote["minOut"])
        if int(quote["minOut"]) > int(quote["outAmount"]):
            raise ValueError("Minimum exceeds estimate")
        data = {
            "source": source, "destination": destination, "amount_usdc": _usdc(units),
            "estimated_usdc": estimated, "minimum_usdc": minimum,
            "provider": quote["provider"], "expires_at_ms": expiry,
            "fee_bps": (quote.get("fee") or {}).get("bps"),
            "additional_source_fee": quote.get("additionalSourceFee"),
            "warning": quote.get("warning"),
            "review_url": HOST + path + "#bridgeTicket",
        }
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {"success": False, "error": "No matching USDC preview available. Try again later."}
    return {"success": True, "data": data}
