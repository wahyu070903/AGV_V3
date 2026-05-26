import os
from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    share_dir = get_package_share_directory('turtlebot3_gazebo')

    world_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(share_dir, 'launch', 'turtlebot3_world.launch.py')
        )
    )

    rviz_config_file = os.path.join(
        share_dir,
        'rviz',
        'tb3_gazebo.rviz'
    )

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
        world_launch,
        rviz2,
    ])