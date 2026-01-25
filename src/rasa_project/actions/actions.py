import requests
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

class ActionMoveToGoal(Action):
    def name(self) -> str:
        # domain.yml의 actions 리스트에 있는 이름과 정확히 일치해야 함
        return "action_move_to_goal"

    def run(self, dispatcher, tracker, domain):
        # NLU에서 추출한 location 엔티티 값을 가져옴
        location = tracker.get_slot("location")
        
        # 맵상의 좌표 정의
        goals = {
            "안방": {"x": -3.636, "y": 3.619, "yaw": 0.0},
            "거실": {"x": 2.87, "y": 7.41, "yaw": 0.0}, # 거실과 안방 좌표가 같으니 나중에 수정하세요!
            "주방": {"x": 3.5, "y": -1.2, "yaw": 0.0},
        }

        if not location:
            dispatcher.utter_message(text="어느 장소로 가야 할지 모르겠어요. 다시 말씀해 주세요.")
            return []

        if location in goals:
            target = goals[location]
            try:
                # 브릿지 서버(Flask 등)에 좌표 전송
                response = requests.post("http://127.0.0.1:5000/go_to", json=target, timeout=2)
                dispatcher.utter_message(text=f"알겠습니다. {location}(으)로 이동을 시작합니다.")
            except Exception as e:
                print(f"DEBUG Error: {e}") 
                dispatcher.utter_message(text="로봇 제어 서버 연결에 실패했습니다.")
        else:
            dispatcher.utter_message(text=f"죄송합니다. '{location}'은(는) 제 지도에 없는 곳입니다.")

        return []