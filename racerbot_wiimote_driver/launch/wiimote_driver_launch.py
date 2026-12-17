"""The Wiimote driver on its own: Joy on /wiimote/joy, nothing that drives.

    ros2 launch racerbot_wiimote_driver wiimote_driver_launch.py
    ros2 launch racerbot_wiimote_driver wiimote_driver_launch.py raw_mode:=true

It also connects the Wiimote over Bluetooth (wiimote_connect --wait): it says
what to press on the Wiimote, pairs or reconnects it, and keeps it connected.
connect:=false leaves Bluetooth alone.

Settings are in config/wiimote_driver.yaml. To drive the car with the
Wiimote, use wiimote_teleop_launch.py instead.
"""

import os

from ament_index_python.packages import get_package_prefix
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import ExecuteProcess
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    config = os.path.join(
        get_package_share_directory('racerbot_wiimote_driver'), 'config',
        'wiimote_driver.yaml')
    connect_script = os.path.join(get_package_prefix('racerbot_wiimote_driver'), 'lib',
                                  'racerbot_wiimote_driver', 'wiimote_connect')
    return LaunchDescription([
        DeclareLaunchArgument('config', default_value=config,
                              description='Driver parameter file.'),
        DeclareLaunchArgument(
            'raw_mode', default_value='false',
            description='true: publish no Joy and leave every LED to /wiimote/led.'),
        DeclareLaunchArgument(
            'connect', default_value='true',
            description='true: pair or reconnect the Wiimote over Bluetooth, saying '
                        'what to press on it. false: leave Bluetooth alone.'),
        ExecuteProcess(
            cmd=[connect_script, '--wait'],
            name='wiimote_connect',
            output='screen',
            condition=IfCondition(LaunchConfiguration('connect')),
        ),
        Node(
            package='racerbot_wiimote_driver',
            executable='wiimote_driver_node',
            name='wiimote_driver_node',
            output='screen',
            emulate_tty=True,
            parameters=[
                LaunchConfiguration('config'),
                {'raw_mode': ParameterValue(LaunchConfiguration('raw_mode'), value_type=bool)},
            ],
        ),
    ])
