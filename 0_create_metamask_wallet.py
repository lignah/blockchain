from bip_utils import (
    Bip39Languages,
    Bip39MnemonicGenerator,
    Bip39MnemonicValidator,
    Bip39SeedGenerator,
    Bip39WordsNum,
    Bip44,
    Bip44Changes,
    Bip44Coins,
)

# MetaMask 기본: 영어 BIP-39 12단어, ETH 경로 m/44'/60'/0'/0/0
mnemonic = Bip39MnemonicGenerator(Bip39Languages.ENGLISH).FromWordsNumber(
    Bip39WordsNum.WORDS_NUM_12
)
mnemonic_str = mnemonic.ToStr()

Bip39MnemonicValidator(Bip39Languages.ENGLISH).Validate(mnemonic_str)

master_seed = Bip39SeedGenerator(mnemonic_str).Generate()
bip44_eth = Bip44.FromSeed(master_seed, Bip44Coins.ETHEREUM)
eth_wallet = (
    bip44_eth.Purpose()
    .Coin()
    .Account(0)
    .Change(Bip44Changes.CHAIN_EXT)
    .AddressIndex(0)
)

print("\n" + "=" * 70)
print("[*] MetaMask 12-word mnemonic :")
print(f"    {mnemonic_str}")
print("-" * 70)
print(f"[*] ETH path        : m/44'/60'/0'/0/0")
print(f"[*] ETH Private Key :\n    {eth_wallet.PrivateKey().Raw().ToHex()}")
print("-" * 70)
print(f"[*] ETH Address     :\n    {eth_wallet.PublicKey().ToAddress()}")
print("=" * 70 + "\n")

del mnemonic, mnemonic_str, master_seed, eth_wallet
