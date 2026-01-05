from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():

    pkg_share = get_package_share_directory('tutorial_robot')
    xacro_file = os.path.join(pkg_share, 'urdf', 'tutorial_bot.urdf.xacro')

    # Start Gazebo (ROS-enabled)
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('gazebo_ros'),
             'launch',
                'gazebo.launch.py'
            )
        )
    )

    # Publish robot_description (xacro is expanded HERE)
    robot_state_publisher = Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': ParameterValue(
                    os.popen(f'xacro {xacro_file}').read(),
                    value_type=str
                    ),
                'use_sim_time': True
                }]
            )



    # Spawn robot AFTER Gazebo + robot_description are ready
    spawn_robot = TimerAction(
        period=10.0,
        actions=[
            Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                arguments=[
                    '-topic', 'robot_description',
                    '-entity', 'tutorial_bot',
                    '-x', '0',
                    '-y', '0',
                    '-z', '1.0'
                ],
                output='screen'
            )
        ]
    )

    # Start RViz AFTER everything is stable
    rviz = TimerAction(
        period=15.0,
        actions=[
            Node(
                package='rviz2',
                executable='rviz2',
                output='screen',
                parameters=[{'use_sim_time': True}]
            )
        ]
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_robot,
        rviz
    ])

