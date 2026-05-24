import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable
from launch_ros.actions import Node


def generate_launch_description():

    pkg_share = get_package_share_directory('sim')

    default_world = os.path.join(
        pkg_share,
        'world',
        'maze_world.sdf'
    )

    default_xacro = os.path.join(
        pkg_share,
        'urdf',
        'agv.xacro'
    )

    bridge_config = os.path.join(
        pkg_share,
        'config',
        'ros_gz_bridge_gazebo.yaml'
    )

    rviz_config_file = os.path.join(
        pkg_share,
        'config',
        'display.rviz'
    )

    # Gazebo Sim
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': f'{default_world} -r -v1',
            'on_exit_shutdown': 'true',
        }.items(),
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            {
                'robot_description': Command(
                    [
                        FindExecutable(name='xacro'),
                        ' ',
                        default_xacro,
                    ]
                ),
                'use_sim_time': True,
            }
        ],
    )

    
    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{'use_sim_time': True}],
    )

    # Spawn robot after Gazebo starts
    spawn_robot = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                name='spawn_robot',
                output='screen',
                arguments=[
                    '-name', 'agv',
                    '-topic', '/robot_description',
                    "-allow_renaming", "false",
                    '-x', '-9.0',
                    '-y', '-8.0',
                    '-z', '0.32',
                    '-Y', '0.0',
                ],
            )
        ],
    )

    # ROS <-> Gazebo bridge
    ros_gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='ros_gz_bridge',
        output='screen',
        parameters=[
            {
                'config_file': bridge_config,
                'use_sim_time': True,
            }
        ],
    )

    # RViz
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[
            {
                'use_sim_time': True,
            }
        ],
    )

    return LaunchDescription([
        gz_sim,
        robot_state_publisher,
        joint_state_publisher_node,
        spawn_robot,
        ros_gz_bridge,
        rviz2,
    ])