import requests
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

class ActionMoveToGoal(Action):
    def name(self) -> str:
        return "action_move_to_goal"

    def run(self, dispatcher, tracker, domain):
        # NLU에서 추출한 location 엔티티 값을 가져옴
        location = tracker.get_slot("location")
        
        # 메이커스페이스 주요 설비 좌표 정의
        goals = {
            "레이저 커터": {"x": -8.457199, "y": 7.065093, "yaw": 0.0},
            "3D 프린터": {"x": -9.903312, "y": -1.890138, "yaw": 0.0},
            "책상": {"x": 0.873963, "y": 10.689601, "yaw": 0.0},
            "공구함": {"x": -3.861714, "y": -4.300312, "yaw": 0.0},
            "충전": {"x": 0.0, "y": 0.0, "yaw": 0.0},
        }

        if not location:
            dispatcher.utter_message(text="어느 설비로 가야 할지 모르겠어요. 다시 말씀해 주세요.")
            return []

        # 사용자가 말한 위치가 goals에 있는지 확인 (공백 제거 포함)
        target_key = location.replace(" ", "")
        matched_key = next((k for k in goals if k.replace(" ", "") == target_key), None)

        if matched_key:
            target = goals[matched_key]
            try:
                # 브릿지 서버(Flask 등)에 좌표 전송
                response = requests.post("http://127.0.0.1:5000/go_to", json=target, timeout=2)
                dispatcher.utter_message(text=f"알겠습니다. {matched_key}(으)로 이동을 시작합니다.")
            except Exception as e:
                print(f"DEBUG Error: {e}") 
                dispatcher.utter_message(text="로봇 제어 서버 연결에 실패했습니다.")
        else:
            dispatcher.utter_message(text=f"죄송합니다. '{location}'은(는) 제가 아직 모르는 구역입니다.")

        return []