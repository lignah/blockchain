'''
마스터 시드를 이용해 특정 인덱스의 개인키와 지갑주소 탐색
Bip44 경로로 오프라인 연산하는 스크립트
'''
# https://sepolia-faucet.pk910.de/  테스트넷 무료충전

import os
from dotenv import load_dotenv
from bip_utils import Bip44, Bip44Coins, Bip44Changes

load_dotenv()
master_seed_hex = os.getenv("MASTER_SEED") # 64byte str hooked from frida

# [Search Index Format]
search_index = "20-26"   # [Usage] : "0-5" or "20260621"


def ret_parse_target_array(idx):
    """인덱스를 해석해 배열 리턴"""
    if "-" in idx:
        try:
            start_str, end_str = idx.split("-")
            start, end = int(start_str), int(end_str)
            if start > end:
                start, end = end, start         # 정렬 예외 처리
            return list(range(start, end + 1))  # end를 포함하기 위해 +1
        except ValueError:
            print('[!] 범위 지정 형식 틀림 (must be correct format : search_index = "1-4")')
            return None
    else:
        try:
            return [int(idx)]
        except ValueError:
            print('[!] 인덱스 입력 형식 틀림 (must be correct format : search_index = "1-4")')
            return None

def main():
    # 시드 유효성 검증
    cleaned_seed = master_seed_hex.strip().replace(" ", "").replace("\n", "")
    if len(cleaned_seed) != 128:
        print("[!] 마스터 시드 길이가 올바르지 않습니다. (must me 64byte hex)")
        return

    # 유저 타깃 문자열 파싱
    indices = ret_parse_target_array(search_index)
    if not indices:
        return

    print(f"\12[+] 탐색한 인덱스 개수: {len(indices)}")
    print("-" * 75)

    try:
        seed_bytes = bytes.fromhex(cleaned_seed)
        # set eth_coin context
        bip44_mst_ctx = Bip44.FromSeed(seed_bytes, Bip44Coins.ETHEREUM)
        
        # 추출된 인덱스 배열을 순회하며 랜덤 액세스
        for idx in indices:
            bip44_addr_ctx = (
                bip44_mst_ctx.Purpose()
                .Coin()
                .Account(0)
                .Change(Bip44Changes.CHAIN_EXT)
                .AddressIndex(idx)
            )
            
            private_key_hex = bip44_addr_ctx.PrivateKey().Raw().ToHex()
            public_address = bip44_addr_ctx.PublicKey().ToAddress()
            
            print(f"[+] m/44'/60'/0'/0/, idx: {idx}")
            print(f"  ▪  ETH Private Key : {private_key_hex}")
            print(f"  ▪  ETH CoinAddress : {public_address}")
            print("-" * 75 + '\12')

    except Exception as e:
        print(f"[!] 암호 연산 에러] {str(e)}")

if __name__ == "__main__":
    main()