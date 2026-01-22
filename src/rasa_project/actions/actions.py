import requests  # 신규 추가 (HTTP 통신용)
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

# --- 기존에 있던 코드 ---
class ActionTest(Action):
    def name(self):
        return "action_test"

    def run(self, dispatcher, tracker, domain):
        dispatcher.utter_message(text="Action 서버 연결 성공!")
        return []

# --- 새로 추가할 자율주행 코드 ---
class ActionMoveToGoal(Action):
    def name(self) -> str:
        return "action_move_to_goal"

    def run(self, dispatcher, tracker, domain):
        # NLU에서 'location' 엔티티를 추출
        location = next(tracker.get_latest_entity_values("location"), None)
        
        # 맵상의 좌표 정의
        goals = {
            "안방": {"x": -3.636, "y": 3.619, "yaw": 0.0},
            # 나중에 거실이나 주방 좌표를 추가하려면 여기에 이어서 쓰면 됩니다.
        }

        if location in goals:
            target = goals[location]
            try:
                # ROS2 브릿지 서버(포트 5000번 가정)로 좌표 전송
                response = requests.post("http://localhost:5000/go_to", json=target, timeout=2)
                dispatcher.utter_message(text=f"{location}(으)로 이동을 시작할게요.")
            except:
                dispatcher.utter_message(text="ROS2 브릿지 노드가 켜져 있는지 확인해주세요.")
        else:
            dispatcher.utter_message(text=f"{location}이(가) 어디인지 제 지도에는 없어요.")

        return []