import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.substitutions import Command

def generate_launch_description():
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    pkg_vehicle_gazebo = get_package_share_directory('vehicle_gazebo')
    pkg_vehicle_description = get_package_share_directory('vehicle_description')

    # 1. 공식 가제보 런치 포함 (가장 안전한 방식)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={'world': os.path.join(pkg_vehicle_gazebo, 'worlds', 'makerspace_final.sdf')}.items()
    )

    # 2. 로봇 설명 로드
    xacro_file = os.path.join(pkg_vehicle_description, 'urdf', 'vehicle.xacro')
    robot_description_raw = Command(['xacro ', xacro_file])

    # 3. 노드 설정
    return LaunchDescription([
        gazebo,
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description_raw, 'use_sim_time': True}]
        ),
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            parameters=[{'use_sim_time': True}]
        ),
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-topic', 'robot_description', '-entity', 'vehicle', '-z', '0.5'],
            output='screen'
        ),
    ])