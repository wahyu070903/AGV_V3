import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():

    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    pkg_agv = get_package_share_directory('agv')

    # ✅ Tell Gazebo where to find package resources
    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(pkg_agv, '..') + ':' +
              os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    )

    # URDF
    urdf_file = os.path.join(pkg_agv, 'urdf', 'agv.urdf')
    with open(urdf_file, 'r') as f:
        robot_description_content = f.read()

    robot_description = {'robot_description': robot_description_content}

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': '-r empty.sdf'}.items()
    )

    spawn_robot = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='ros_gz_sim',
                executable='create',
                output='screen',
                arguments=[
                    '-topic', '/robot_description',
                    '-name', 'agv',
                    '-allow_renaming', 'false',
                    '-x', '0.0', '-y', '0.0', '-z', '1.0', '-Y', '0.0'
                ]
            )
        ]
    )

    return LaunchDescription([
        gz_resource_path,       # ✅ must be first
        robot_state_publisher,
        gazebo,
        spawn_robot,
    ])