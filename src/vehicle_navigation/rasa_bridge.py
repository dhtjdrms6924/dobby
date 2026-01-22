#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
import threading
from flask import Flask, request, jsonify

app = Flask(__name__)
bridge_node = None

class Nav2BridgeNode(Node):
    def __init__(self):
        super().__init__('rasa_nav2_bridge')
        self._action_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')

    def send_goal(self, x, y, yaw):
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()

        goal_msg.pose.pose.position.x = float(x)
        goal_msg.pose.pose.position.y = float(y)
        # Yaw값을 쿼터니언으로 변환 (간단히 z값만 설정)
        goal_msg.pose.pose.orientation.z = float(yaw) 
        goal_msg.pose.pose.orientation.w = 1.0

        self._action_client.wait_for_server()
        self.get_logger().info(f'목표 전송 중: x={x}, y={y}')
        return self._action_client.send_goal_async(goal_msg)

@app.route('/go_to', methods=['POST'])
def go_to():
    data = request.json
    x, y, yaw = data.get('x'), data.get('y'), data.get('yaw', 0.0)
    
    if bridge_node:
        bridge_node.send_goal(x, y, yaw)
        return jsonify({"status": "success", "message": f"Moving to {x}, {y}"}), 200
    return jsonify({"status": "error"}), 500

def run_flask():
    app.run(host='0.0.0.0', port=5000)

def main(args=None):
    global bridge_node
    rclpy.init(args=args)
    bridge_node = Nav2BridgeNode()
    
    # Flask를 별도 스레드에서 실행
    threading.Thread(target=run_flask, daemon=True).start()
    
    rclpy.spin(bridge_node)
    bridge_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()