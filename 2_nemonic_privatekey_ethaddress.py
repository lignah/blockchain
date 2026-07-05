import json
from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes

mnemonic = json.loads(open(".env.json", "r").read())["MetaMask_nemonic"]
master_seed = Bip39SeedGenerator(mnemonic).Generate()

# eth 표준 경로 m/44'/60'/0'/0/0
bip44_eth = Bip44.FromSeed(master_seed, Bip44Coins.ETHEREUM)
eth_wallet = bip44_eth.Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT).AddressIndex(0)

priv_key = eth_wallet.PrivateKey().Raw().ToHex()
pub_addr = eth_wallet.PublicKey().ToAddress()

print("\12" + "=" * 70)
print(f"[*] ETH Private Key :\12    { priv_key }")
print("-" * 70)
print(f"[*] ETH CoinAddress :\12    { pub_addr }")
print("="*70 + "\12")