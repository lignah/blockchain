from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes

print("=" * 70)
mnemonic = input("[*] 메타마스크 복구 구문 입력 :\12").strip()
print("=" * 70)

master_seed = Bip39SeedGenerator(mnemonic).Generate()
bip44_eth = Bip44.FromSeed(master_seed, Bip44Coins.ETHEREUM)
eth_wallet = bip44_eth.Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT).AddressIndex(0)
priv_key = eth_wallet.PrivateKey().Raw().ToHex()
pub_addr = eth_wallet.PublicKey().ToAddress()

print("\12" + "=" * 70)
print(f"[*] ETH Private Key :\12    { priv_key }")
print("-" * 70)
print(f"[*] ETH CoinAddress :\12    { pub_addr }")
print("="*70 + "\12")

del mnemonic, master_seed, priv_key