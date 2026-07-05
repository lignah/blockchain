import json
import time
import requests
from bip_utils import Bip44, Bip44Coins, Bip44Changes

master_seed_hex = json.loads(open(".env.json", "r").read())["MASTER_SEED"]
RPC_URL = f"https://eth-sepolia.g.alchemy.com/v2/{json.loads(open('.env.json', 'r').read())['ALCHEMY_API_KEY']}"

SCAN_START_INDEX = 0
SCAN_END_INDEX   = 100
BATCH_SIZE       = 30    # 한 번에 330 CU 소모, 리밋걸리면 숫자 내리면됨


def activewallet_scanner():
    print("=" * 81)
    print("[*] JSON-RPC BATCH SCANNER - Active Wallet Scanner")
    print("-" * 81)

    seed_bytes = bytes.fromhex(master_seed_hex.strip())
    bip44_mst_ctx = Bip44.FromSeed(seed_bytes, Bip44Coins.ETHEREUM)
    change_ctx = bip44_mst_ctx.Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT)

    current_idx = SCAN_START_INDEX
    total_found = 0
    start_time = time.time()

    while current_idx < SCAN_END_INDEX:
        loop_start_time = time.time()
        batch_end = min(current_idx + BATCH_SIZE, SCAN_END_INDEX)
        json_rpc_payload = []

        for idx in range(current_idx, batch_end):
            addr_ctx = change_ctx.AddressIndex(idx)
            addr = addr_ctx.PublicKey().ToAddress()
            
            json_rpc_payload.append({
                "jsonrpc": "2.0",
                "method": "eth_getTransactionCount",
                "params": [addr, "latest"],
                "id": idx
            })

        headers = {'Content-Type': 'application/json'}
        try:
            try:
                response = requests.post(RPC_URL, data=json.dumps(json_rpc_payload), headers=headers, timeout=10)
            except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
                print(f"\n[!] 서버 연결 거부. 10초 대기 후 Index {current_idx}부터 재시도...\12")
                time.sleep(10)
                continue
            
            if response.status_code == 429:
                print(f"\n[!] 속도 제한. 5초 후 Index {current_idx}부터 재시도.\12")
                time.sleep(5)
                continue 
                
            elif response.status_code != 200:
                print(f"\n[!] Status Code: {response.status_code}\12")
                current_idx += BATCH_SIZE
                continue
                
            responses_json = response.json()

            has_internal_error = False
            for resp in responses_json:
                if "error" in resp:
                    has_internal_error = True
                    break
            
            if has_internal_error:
                print(f"\12[!] HTTP 200 camouflage error. 3초 쉰 뒤 Index {current_idx}부터 재시도\12")
                time.sleep(3)
                continue

            for resp in responses_json:
                target_idx = resp.get("id")
                result_hex = resp.get("result", "0x0")
                tx_count = int(result_hex, 16)

                if tx_count > 0:
                    active_ctx = change_ctx.AddressIndex(target_idx)
                    active_addr = active_ctx.PublicKey().ToAddress()
                    priv_key = active_ctx.PrivateKey().Raw().ToHex()
                    
                    print("\12\12[+] active address found")
                    print("-" * 81)
                    print(f"  ▪ 경로 인덱스: m/44'/60'/0'/0/{target_idx} idx: ({target_idx:,})")
                    print(f"  ▪ 지갑 주소  : {active_addr}")
                    print(f"  ▪ 개인키     : {priv_key}")
                    print(f"  ▪ 발신 트랜잭션 수: {tx_count}건")
                    total_found += 1

            elapsed = time.time() - start_time
            scanned_in_session = batch_end - SCAN_START_INDEX
            speed = scanned_in_session / elapsed if elapsed > 0 else 0
            print(f"[*] 스캐닝 진행률: {batch_end:,} / {SCAN_END_INDEX:,} 완료 ({int(speed):,} id/sec)      ", end="\r")

        except Exception as e:
            print(f"\n[!]: scan error: {str(e)}\12")

        # [동적 유량 제어]
        TARGET_CU_PER_SEC = 300                                     # 목표 초당 CU
        current_batch_cu = (batch_end - current_idx) * 11           # 이번 배치에서 쓴 총 CU
        target_loop_duration = current_batch_cu / TARGET_CU_PER_SEC # 유지해야 하는 최소 루프 시간
        
        # 걸린 시간 (네트워크 통신 시간 포함)
        elapsed_loop_time = time.time() - loop_start_time
        
        # 목표 시간보다 빠르게 끝났으면 남은 시간만큼 휴식
        sleep_needed = target_loop_duration - elapsed_loop_time
        if sleep_needed > 0:
            time.sleep(sleep_needed)

        current_idx += BATCH_SIZE

    total_elapsed = time.time() - start_time
    
    print("\12\12")
    print("-" * 81)
    print(f"[*] 스캔 계정 수 : {SCAN_END_INDEX - SCAN_START_INDEX:,} 개")
    print(f"[*] 활성 계정 수 : {total_found} 개")
    print(f"[*] 총 소요 시간 : {total_elapsed:.2f} 초")
    print("=" * 81)

if __name__ == "__main__":
    activewallet_scanner()