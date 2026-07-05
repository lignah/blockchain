import time
import sys
import itertools
from web3.exceptions import TransactionNotFound

import json
from web3 import Web3

# ======================================================================
# eth mainnet
# RPC_URL = "https://rpc.ankr.com/eth"
# CHAIN_ID = 1
# ======================================================================

SEPOLIA  = 11155111

RPC_URL  = "https://ethereum-sepolia-rpc.publicnode.com"
CHAIN_ID = SEPOLIA

PRIVATE_KEY  = json.loads(open(".env.json", "r").read())["private_key_idx26"]
TO_ADDRESS   = "0xa88B47596023418075fB49aB7078A9dc8909607b"     # e.g., idx25
FLAG         = "Aa"                                             # 0x4161


def broadcasting():
    print("=" * 74)

    # blockchain net (RPC node) connect
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        print(rf"[!] 블록체인 노드에 연결할 수 없음 : { w3.provider }")
        return

    account = w3.eth.account.from_key(PRIVATE_KEY)
    my_address = account.address

    print(f"[+] 발신 지갑 주소 : { my_address }")
    print(f"[+] 수신 지갑 주소 : { TO_ADDRESS }")

    # 잔고 확인
    before_balance = w3.eth.get_balance(my_address)
    print(f"[+] 현재 지갑 잔고 : { w3.from_wei(before_balance, 'ether') } ETH")


    # string --encoding--> hex
    hex_data = w3.to_hex(FLAG.encode('utf-8'))
    print(f"[+] encoded flag data: {hex_data}")
    print("-" * 74)
    print("[*] packing the transaction data...")
    
    # 이더리움 표준 트랜잭션 객체 구조화
    tx_packet = {
        'nonce': w3.eth.get_transaction_count(my_address), # 지갑의 거래 횟수
        'to': TO_ADDRESS,                                  # 수신자에 나를 넣으면 self-transaction
        'value': w3.to_wei(0, 'ether'),                    # 송금 금액: 0 ETH
        # gas == 차 기름값
        'maxFeePerGas': w3.eth.gas_price,
        'maxPriorityFeePerGas': w3.eth.max_priority_fee,
        # 'gas': 25000,                                      # 가스 리밋
        # 'maxFeePerGas': w3.to_wei(25, 'gwei'),             # 기본 가스 단가
        # 'maxPriorityFeePerGas': w3.to_wei(1.5, 'gwei'),    # 채굴자 팁
        'chainId': CHAIN_ID,                               # 네트워크 식별 번호
        'data': hex_data                                   # FLAG
    }

    try:
        # == asking the blockchain network to estimate gas usage ==
        estimated_gas = w3.eth.estimate_gas(tx_packet)
        tx_packet['gas'] = int(estimated_gas * 1.1)

        print(f"[*] signing the transaction...")
        signed_tx = w3.eth.account.sign_transaction(tx_packet, PRIVATE_KEY)
        
        # 서명된 raw data를 blockchain_network(=nodes)로 전송(broadcasting)
        print("[*] Broadcasting...")
        tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)


        # 영수증 발행될 때까지 대기
        print("[*] Waiting for transaction to be mined... ", end="", flush=True)
        spinner = itertools.cycle(['-', '\\', '|', '/'])
        while True:
            try:
                tx_receipt = w3.eth.get_transaction_receipt(tx_hash)
                break
            except TransactionNotFound:
                sys.stdout.write(next(spinner))
                sys.stdout.flush()
                time.sleep(0.1)
                sys.stdout.write('\b')
        print("!")
        print("[*] Transaction successfully mined")


        # 사용된 가스량, eth transaction default fee = 21,000 gas
        actual_gas_used = tx_receipt['gasUsed']
        print(f"[+] 소모된 가스량: {actual_gas_used} gas" )

        # 전송후 잔고
        after_balance = w3.eth.get_balance(my_address)
        print(f"[+] 전송전 잔고: { w3.from_wei(before_balance, 'ether') } ETH")
        print(f"[+] 전송후 잔고: { w3.from_wei(after_balance, 'ether') } ETH")
        print(f"[+] 나간 가스비: { w3.from_wei(before_balance - after_balance, 'ether') } ETH")

        # 영수증
        tx_hash_hex = w3.to_hex(tx_hash)
        print("-" * 74)
        print(f"[+] Transaction Hash :\12    > {tx_hash_hex}")
        if CHAIN_ID == SEPOLIA:
            print(f"[+] Link :\12    > https://sepolia.etherscan.io/tx/{tx_hash_hex}")
        else:
            print(f"[+] Link :\12    > https://etherscan.io/tx/{tx_hash_hex}")
        print("=" * 74, "\12")

    except Exception as e:
        print(f"\n[!] 에러 : {str(e)}\12")

if __name__ == "__main__":
    broadcasting()