import requests
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
import time

class ActionMoveToGoal(Action):
    def name(self) -> str:
        # 이 이름이 domain.yml의 actions 리스트에 있는 이름과 반드시 같아야 합니다.
        return "action_move_to_goal"

    def run(self, dispatcher, tracker, domain):
        # 엔티티 또는 슬롯에서 location 값을 가져옵니다.
        location = tracker.get_slot("location") or next(tracker.get_latest_entity_values("location"), None)
        
        # 맵상의 좌표 정의 (안방 좌표 포함)
        goals = {
            "안방": {"x": -3.636, "y": 3.619, "yaw": 0.0},
            "거실": {"x": 1.2, "y": 0.5, "yaw": 0.0},
            "주방": {"x": 3.5, "y": -1.2, "yaw": 0.0},
        }

        if not location:
            dispatcher.utter_message(text="어느 장소로 이동할까요? 안방, 거실 등이 가능합니다.")
            return []

        if location in goals:
            target = goals[location]

            # actions.py 수정
            try:
                # localhost 대신 127.0.0.1을 사용해 보세요.
                response = requests.post("http://127.0.0.1:5000/go_to", json=target, timeout=2)
                dispatcher.utter_message(text=f"확인했습니다. {location}(으)로 이동을 시작합니다.")
            except Exception as e:
                # 어떤 에러인지 터미널에 더 자세히 출력되게 수정합니다.
                print(f"DEBUG Error: {e}") 
                dispatcher.utter_message(text="로봇 브릿지 서버와 연결할 수 없습니다.")

        else:
            dispatcher.utter_message(text=f"죄송합니다. '{location}'은(는) 제 지도에 등록되지 않은 곳입니다.")

        return []
