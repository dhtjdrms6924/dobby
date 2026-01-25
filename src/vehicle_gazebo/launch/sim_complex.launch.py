import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():

    # 1. 월드 파일 경로 설정 
    pkg_vehicle_gazebo = get_package_share_directory('vehicle_gazebo')
    world_path = os.path.join(pkg_vehicle_gazebo, 'worlds', 'complex_map.sdf')

    # 2. 로봇 설명(URDF) 설정 - 대문자 V 주의
    robot_description_raw = Command([
        'xacro ',
        PathJoinSubstitution([
            FindPackageShare('vehicle_description'),
            'urdf',
            'Vehicle.xacro'
        ])
    ])

    robot_description_param = ParameterValue(robot_description_raw, value_type=str)

    return LaunchDescription([

        # 3. Gazebo 실행
        ExecuteProcess(
            cmd=['gazebo', '--verbose', world_path, '-s', 'libgazebo_ros_factory.so'],
            output='screen'
        ),

        # 4. Robot State Publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description_param,
                'use_sim_time': True
            }]
        ),

        # 5. Joint State Publisher
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            parameters=[{'use_sim_time': True}]
        ),

        # 6. Spawn robot (따옴표 처리가 핵심입니다!)
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-topic', 'robot_description',
                '-entity', 'vehicle',  # <--- 여기에 따옴표가 반드시 있어야 합니다!
                '-x', '0.0', '-y', '0.0', '-z', '0.5' 
            ],
            output='screen'
        )
    ])