#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import serial
import struct

class RRCLiteHardwareBridge(Node):
    def __init__(self):
        super().__init__('rrc_lite_hardware_bridge')
        
        # 1. 시리얼 설정 (라즈베리 파이 5와 RRC Lite 연결)
        # 이미지에 명시된 USB Type-C 포트 연결 시 보통 아래 경로입니다.
        self.ser = serial.Serial('/dev/ttyACM0', 115200, timeout=0.1)
        
        # 2. 구독자: 자율주행 알고리즘(Nav2)의 속도 명령을 받음
        self.subscription = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_vel_callback, 10)
            
        self.get_logger().info('RRC Lite 하드웨어 브릿지가 가동되었습니다.')

    def cmd_vel_callback(self, msg):
        # 로봇 전체의 선속도와 각속도 추출
        vx = msg.linear.x
        vy = msg.linear.y
        w = msg.angular.z

        # 3. 데이터 패킹 (프로토콜 적용)
        # [0xAA][0x55][FUNC:0x01][LEN:12][DATA:vx,vy,w(각4바이트)][CHECKSUM]
        func = 0x01
        data = struct.pack('<fff', vx, vy, w) # float 3개 (12바이트)
        length = len(data)
        
        # 체크섬 계산 (간단한 Sum 방식 예시)
        header = [0xAA, 0x55, func, length]
        checksum = sum(header + list(data)) & 0xFF
        
        # 최종 패킷 생성
        packet = bytearray(header) + data + bytearray([checksum])
        
        try:
            self.ser.write(packet)
            # self.get_logger().info(f'전송 성공: vx={vx:.2f}, vy={vy:.2f}, w={w:.2f}')
        except Exception as e:
            self.get_logger().error(f'시리얼 전송 에러: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = RRCLiteHardwareBridge()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()