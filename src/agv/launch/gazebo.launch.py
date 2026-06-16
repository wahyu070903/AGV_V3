import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():

    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    pkg_agv = get_package_share_directory('agv')

    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(pkg_agv, '..') + ':' +
              os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    )

    
    urdf_file = os.path.join(pkg_agv, 'urdf', 'agv.urdf')
    with open(urdf_file, 'r') as f:
        robot_description_content = f.read()

    robot_description = {'robot_description': robot_description_content}
    world_file = os.path.join(pkg_agv, 'world', 'myworld.world')

    rviz_config_file = os.path.join(pkg_agv, 'config', 'display.rviz')
    ros_gz_bridge_config = os.path.join(pkg_agv, 'config', 'ros_gz_bridge_gazebo.yaml')
    ps4_config = os.path.join(pkg_agv, 'config', 'ps4_teleop.yaml')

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
        launch_arguments={'gz_args': f'-r {world_file}'}.items()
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

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_file],
        output='screen'
    )

    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher'
    )

    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui'
    )
    
    ros_gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'config_file': ros_gz_bridge_config}],
        output='screen'
    )

    joy_node = Node(
        package='joy',
        executable='joy_node',
        name='joy_node',
        output='screen'
    )

    teleop_node = Node(
        package='teleop_twist_joy',
        executable='teleop_node',
        name='teleop_twist_joy',
        parameters=[ps4_config],
        output='screen'
    )

    return LaunchDescription([
        gz_resource_path,
        robot_state_publisher,
        gazebo,
        spawn_robot,
        rviz_node,
        ros_gz_bridge,
        # joy_node,
        # teleop_node,
    ])