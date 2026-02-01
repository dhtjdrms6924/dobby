import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node

def generate_launch_description():
    # 1. 패키지 경로 설정
    pkg_nav = get_package_share_directory('vehicle_navigation')
    pkg_desc = get_package_share_directory('vehicle_description')
    
    # 2. 파일 경로 설정
    xacro_file = os.path.join(pkg_desc, 'urdf', 'vehicle.xacro')
    rviz_config = os.path.join(pkg_nav, 'rviz', 'mapping.rviz') # rviz 설정파일이 있다면 경로 지정
    
    # 3. 런치 설정
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')

    return LaunchDescription([
        # --- [1] Robot State Publisher (URDF 기반 TF 계산) ---
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'use_sim_time': use_sim_time,
                'robot_description': Command(['xacro ', xacro_file])
            }]
        ),

        # --- [2] Joint State Publisher (바퀴 관절 상태 보고) ---
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='joint_state_publisher',
            parameters=[{'use_sim_time': use_sim_time}]
        ),

        # --- [3] SLAM Toolbox (실시간 매핑) ---
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                os.path.join(get_package_share_directory('slam_toolbox'), 'launch', 'online_async_launch.py')
            ]),
            launch_arguments={'use_sim_time': use_sim_time}.items()
        ),

        # --- [4] RViz2 (시각화) ---
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config] if os.path.exists(rviz_config) else [],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
    ])