import os
import time
from binance.client import Client
from dotenv import load_dotenv

load_dotenv()

# Module-level cache — the client is created once and reused
# across the whole program run, instead of reconnecting on every call.
_client = None


def get_binance_client():
#Returns a cached Binance Futures Testnet client, creating it on first call.
    global _client

    if _client is not None:
        return _client

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        raise ValueError("API key/secret not found. Check your .env file.")

    client = Client(api_key, api_secret, testnet=True)
    # Binance migrated Futures Testnet ("Demo Trading") to a new domain.
    # The old testnet.binancefuture.com/fapi URL (used by python-binance's
    # default testnet=True flag) is outdated as of mid-2026 — API calls must
    # go to demo-fapi.binance.com instead. Key generation still happens on
    # the old GUI domain, but actual requests need this override
    client.FUTURES_URL = "https://demo-fapi.binance.com/fapi"



    # Correct for local clock drift. Binance rejects signed requests if the
    # client's timestamp differs from the server's by more than ~5 seconds
    # (error -1021). Rather than relying on the OS clock being perfectly
    # synced, we calculate the offset once and let python-binance apply it
    
    server_time = client.futures_time()["serverTime"]
    local_time = int(time.time() * 1000)
    client.timestamp_offset = server_time - local_time

    _client = client
    return _client