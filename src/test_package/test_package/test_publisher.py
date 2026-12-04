import rclpy
from custom_interfaces.msg import ExampleOfCustomMsg
from rclpy.node import Node

class TestPublisher (Node):
    # constructor
    def __init__ (self):
        super().__init__('test_publisher')
        self.should_execute = True
        self.msgCounter = float(0)
        self.msgText = 'DESTROY LINEFOLLOWER!'

        # add test_publisher_text param to cli command
        self.declare_parameter('test_publisher_text', self.msgText)
        # create publisher which will send our message to test_topic
        self.publisher = self.create_publisher(ExampleOfCustomMsg, 'test_topic', 10)
        # create timer which will trigger publisher every sec
        self.timer = self.create_timer(1, self.timerCallback)

    
    def timerCallback (self):
        # read test_publisher_text param from cli command (if lauch node dirrectly)
        self.msgText = self.get_parameter('test_publisher_text').value
        # create message
        msg = ExampleOfCustomMsg()
        msg.custom_string = self.msgText
        msg.custom_number = self.msgCounter
        msg.custom_bool = self.should_execute

        # publish message in topic
        self.publisher.publish(msg)

        self.msgCounter += 1


def main(args=None):
    rclpy.init(args=args)
    # create node object from class
    node = TestPublisher()
    node.get_logger().info('O kurwa, test publisher works. Now try to run test subscriber')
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
