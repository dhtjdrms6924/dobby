import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from typing import Any, Text, Dict, List
import time

class ActionMoveToGoal(Action):
    def name(self) -> Text:
        return "action_move_to_goal"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # 1. NLU에서 추출한 위치 슬롯 가져오기
        location = tracker.get_slot("location")
        
        # 2. 메이커스페이스 주요 설비 좌표 정의 (Nav2 기준)
        goals = {
            "레이저 커터": {"x": -8.457199, "y": 7.065093, "qz": 0.0, "qw": 1.0},
            "3D 프린터": {"x": -9.903312, "y": -1.890138, "qz": 0.0, "qw": 1.0},
            "책상": {"x": 0.873963, "y": 10.689601, "qz": 0.0, "qw": 1.0},
            "공구함": {"x": -3.861714, "y": -4.300312, "qz": 0.0, "qw": 1.0},
            "충전": {"x": 0.0, "y": 0.0, "qz": 0.0, "qw": 1.0},
        }

        if not location:
            dispatcher.utter_message(text="어느 설비로 이동할지 말씀해 주세요.")
            return []

        # 공백 제거 후 일치하는 장소 찾기
        target_key = location.replace(" ", "")
        matched_key = next((k for k in goals if k.replace(" ", "") == target_key), None)

        if matched_key:
            target = goals[matched_key]
            
            try:
                # ROS 2 초기화 확인
                if not rclpy.ok():
                    rclpy.init()
                
                # 임시 퍼블리셔 노드 생성
                node = rclpy.create_node('rasa_action_publisher')
                # 분산 네트워크 환경(핫스팟)을 고려한 큐 사이즈 설정
                publisher = node.create_publisher(PoseStamped, '/goal_pose', 10)
                
                # 목적지 메시지 생성
                msg = PoseStamped()
                msg.header.frame_id = 'map'
                msg.header.stamp = node.get_clock().now().to_msg()
                msg.pose.position.x = target['x']
                msg.pose.position.y = target['y']
                msg.pose.orientation.z = target['qz']
                msg.pose.orientation.w = target['qw']
                
                # --- [수정 포인트 1] 전송 안정성 확보 ---
                # 데이터가 유실되지 않도록 짧은 간격으로 5번 반복 발행합니다.
                for i in range(5):
                    publisher.publish(msg)
                    time.sleep(0.1)
                
                # --- [수정 포인트 2] 네트워크 발견 대기 ---
                # 삼성 노트북의 Nav2가 노드를 인식할 수 있게 2초간 유지 후 종료합니다.
                time.sleep(2.0)
                
                node.destroy_node()
                
                dispatcher.utter_message(text=f"알겠습니다. {matched_key}(으)로 이동을 시작합니다.")
            except Exception as e:
                dispatcher.utter_message(text=f"ROS 2 통신 에러가 발생했습니다: {e}")
        else:
            dispatcher.utter_message(text=f"죄송합니다. '{location}'은(는) 아직 등록되지 않은 구역입니다.")

        return []