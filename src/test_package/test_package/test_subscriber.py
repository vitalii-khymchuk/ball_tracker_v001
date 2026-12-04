import rclpy
from custom_interfaces.msg import ExampleOfCustomMsg
from rclpy.node import Node

class TestSubscriber (Node):
    # constructor
    def __init__ (self):
        super().__init__('test_subscriber')
        # subscribe to test_topic topic
        self.subscription = self.create_subscription(ExampleOfCustomMsg, 'test_topic', self.listenCallback, 10)

    def listenCallback (self, msg):
        # display content of topic in console
        self.get_logger().info(f'Message received in test_subscriber node: {msg.custom_string},\n Should be exekuted: {msg.custom_bool},\n  message id: {msg.custom_number}')

def main(args=None):
    rclpy.init(args=args)
    # create node object from class
    node = TestSubscriber()
    node.get_logger().info('Test subscriberer works')
    try:
        # run node in infinity loop
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # remove node if app terminated
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
