import hashlib

# 니모닉 구문
mnemonic = b"abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"

# 바이너리 리버싱 -> 솔트 조합 규칙 ("mnemonic" + passwd)
salt = b"mnemonic"

# _BRBIP39DeriveKey => BRPBKDF2 (SHA512, 2048회 연산)
master_seed = hashlib.pbkdf2_hmac('sha512', mnemonic, salt, 2048, dklen=64)

print("\12========================================================")
print(f"[*] Master Seed : \12{ master_seed.hex() }")
print("========================================================\12")