from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    # get param from cli command
    get_text_for_publisher = DeclareLaunchArgument(
        'text',
        default_value='DESTROY LINEFOLLOWER!',
        description='Text for the publisher',
    )
    received_text_param = ParameterValue(LaunchConfiguration('text'), value_type=str)

    # run following nodes
    publihser_test_node = Node(package='test_package', executable='test_publisher', parameters=[{
            'test_publisher_text': received_text_param,
        }])
    subscriber_test_node = Node(package='test_package', executable='test_subscriber')


    return LaunchDescription([
        get_text_for_publisher,
        publihser_test_node,
        subscriber_test_node
    ])