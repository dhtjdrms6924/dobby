import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess, LogInfo
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    # 1. 패키지 경로 확보
    pkg_nav = get_package_share_directory('vehicle_navigation')
    pkg_desc = get_package_share_directory('vehicle_description')
    pkg_gaz = get_package_share_directory('vehicle_gazebo')
    pkg_nav2 = get_package_share_directory('nav2_bringup')

    # 2. 필수 파일 경로 설정
    sim_launch = os.path.join(pkg_gaz, 'launch', 'sim.launch.py')
    nav2_launch = os.path.join(pkg_nav2, 'launch', 'bringup_launch.py')
    
    map_yaml = os.path.join(pkg_nav, 'maps', 'my_map.yaml')
    filter_yaml = os.path.join(pkg_desc, 'config', 'laser_filter.yaml')
    
    # Nav2 기본 파라미터 파일 경로 (이게 비어있으면 Errno 2가 날 수 있음)
    params_file = '/home/ohseonggeun/robot_ws/src/vehicle_navigation/config/nav2_params.yaml'

    return LaunchDescription([
        LogInfo(msg="--- 통합 시스템 가동: Nav2 인자 보정 버전 ---"),

        # 1. Gazebo 시뮬레이션 //라파에는 제거
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(sim_launch)
        ),

        # 2. Laser Filter  //라파에는 제거
        Node(
            package='laser_filters',
            executable='scan_to_scan_filter_chain',
            parameters=[filter_yaml, {'use_sim_time': True}],
            output='screen'
        ),

        # 3. Nav2 Bringup (인자 하나하나 명시적 전달)
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav2_launch),
            launch_arguments={
                'map': map_yaml,
                'use_sim_time': 'True',
                'params_file': params_file,
                'use_rviz': 'True',
                'autostart': 'True'
            }.items()
        ),

        # 4. Rasa Bridge
        ExecuteProcess(
            cmd=['python3', '/home/ohseonggeun/robot_ws/src/vehicle_navigation/rasa_bridge.py'],
            output='screen'
        ),

        # 5. Rasa Action Server
        ExecuteProcess(
            cmd=['/home/ohseonggeun/rasa_ws/venv/bin/python3', '-m', 'rasa_sdk.endpoint', '--actions', 'actions'],
            cwd='/home/ohseonggeun/robot_ws/src/rasa_project',
            output='screen'
        ),
        
        # 실제 하드웨어 연결을 위한 시리얼 브릿지 노드
        Node(
            package='vehicle_navigation',
            executable='hardware_bridge.py', # CMake로 설치 시 파일명 그대로 사용
            name='hardware_bridge',
            output='screen',
            parameters=[{'use_sim_time': False}] # 실제 하드웨어이므로 False
        )
    ])