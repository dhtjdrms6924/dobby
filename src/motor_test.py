import serial
import time

PORT = '/dev/ttyACM0'
BAUD = 921600

def send_hex_command(ser, hex_data):
    # 16진수 문자열을 바이트로 변환하여 전송
    cmd = bytes.fromhex(hex_data)
    ser.write(cmd)
    print(f"Sent: {hex_data}")

try:
    ser = serial.Serial(PORT, BAUD, timeout=1)
    print("Connected! 모터 테스트를 시작합니다.")
    time.sleep(1)

    # 하이원더 계열 표준 바이너리 패킷 예시 (속도 제어)
    # 헤더(55 55) + 길이(07) + 명령(03) + 데이터(모터속도) + 체크섬
    # 아래는 모든 모터를 아주 천천히 돌리는 테스트 값입니다.
    test_packet = "555507030114011424" # 임의의 전진 패킷 예시
    
    # 만약 위 패킷이 안 먹히면, 아래 '가짜' 패킷으로 보드가 반응하는지 봅니다.
    print("Sending Binary Command...")
    send_hex_command(ser, "555507030114011424") 
    
    time.sleep(2)
    
    # 정지 패킷
    print("Stopping...")
    send_hex_command(ser, "55550703010001000c")

    ser.close()
except Exception as e:
    print(f"Error: {e}")