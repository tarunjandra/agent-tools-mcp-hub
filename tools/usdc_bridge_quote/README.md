# USDC bridge quote

Preview how much USDC would arrive on another network via deBridge. The tool calls [Bitpont](https://www.bitpont.com/bridge/base/usdc/solana/usdc/#bridgeTicket) once, with the route, amount and a 50 bps slippage setting. No account, wallet address or API key is required.

Run from this directory with Python 3.11 or later.

```python
from tool import run_tool

result = run_tool(source="base", destination="solana", amount="100.25")
if result["success"]:
    quote = result["data"]
    print(quote["estimated_usdc"], quote["minimum_usdc"])
    print(quote["fee_bps"], quote["additional_source_fee"], quote["warning"])
    print(quote["review_url"])
else:
    print(result["error"])
```

| Parameter | Type | Meaning |
| --- | --- | --- |
| source | string | One of `base`, `solana`, `arbitrum`, `ethereum`, `avalanche`, `polygon` |
| destination | string | Another network from the same list |
| amount | string | Positive USDC decimal with up to 12 whole digits and six fractional digits |

The preview expires at `expires_at_ms` (Unix milliseconds). Routes may be unavailable.
Keep any additional source fee separate from USDC. Its amount is in the smallest units of the indicated token, with its own decimals.
The review link opens the pair. Enter the amount again and check the new quote, [fees](https://www.bitpont.com/fees/) and gas before deciding whether to proceed. The tool cannot sign or submit a transfer.

Run the offline tests with `python -m unittest test_tool`.
