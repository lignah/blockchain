from bip_utils import (
    Bip39Languages,
    Bip39MnemonicValidator,
    Bip39SeedGenerator,
)

# 니모닉 구문 (BIP-39 공식 테스트 벡터)
mnemonic = (
    "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
)

# 단어 목록 + 체크섬 검증
# 실패 시: 단어 수/목록 불일치 -> ValueError, 체크섬 불일치 -> MnemonicChecksumError
Bip39MnemonicValidator(Bip39Languages.ENGLISH).Validate(mnemonic)

# _BRBIP39DeriveKey => BRPBKDF2 (SHA512, 2048회, salt = "mnemonic" + passphrase)
# bip_utils.Bip39SeedGenerator 가 동일 규격을 수행
master_seed = Bip39SeedGenerator(mnemonic).Generate()

print("\n========================================================")
print(f"[*] Mnemonic valid : True")
print(f"[*] Master Seed :\n{master_seed.hex()}")
print("========================================================\n")
