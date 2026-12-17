import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point, Vector3


def clamp(value, low, high):
    return max(low, min(high, value))


class GimbalNode(Node):
    def __init__(self):
        super().__init__('gimbal_node')

        self.declare_parameter('rate_hz', 20.0)
        self.declare_parameter('kp_pan', 0.05)        # rad per step at full offset
        self.declare_parameter('kp_tilt', 0.05)
        self.declare_parameter('deadband', 0.05)      # ignore tiny offsets
        self.declare_parameter('pan_sign', 1.0)       # flip to -1.0 if it moves the wrong way
        self.declare_parameter('tilt_sign', 1.0)
        self.declare_parameter('pan_limit_deg', 60.0)
        self.declare_parameter('tilt_limit_deg', 30.0)
        self.declare_parameter('lost_timeout_s', 0.5)
        self.declare_parameter('search_speed_deg_s', 30.0)
        self.declare_parameter('search_tilt_step_deg', 15.0)

        self.rate_hz = self.get_parameter('rate_hz').value
        self.kp_pan = self.get_parameter('kp_pan').value
        self.kp_tilt = self.get_parameter('kp_tilt').value
        self.deadband = self.get_parameter('deadband').value
        self.pan_sign = self.get_parameter('pan_sign').value
        self.tilt_sign = self.get_parameter('tilt_sign').value
        self.pan_limit = math.radians(self.get_parameter('pan_limit_deg').value)
        self.tilt_limit = math.radians(self.get_parameter('tilt_limit_deg').value)
        self.lost_timeout = self.get_parameter('lost_timeout_s').value
        self.search_speed = math.radians(self.get_parameter('search_speed_deg_s').value)
        self.search_tilt_step = math.radians(self.get_parameter('search_tilt_step_deg').value)

        self.pan = 0.0    # radians, positive = camera turned right
        self.tilt = 0.0   # radians, positive = camera tilted up

        self.last_ball = None          # (x, y)
        self.last_ball_time = None     # rclpy Time
        self.searching = False
        self.pan_dir = 1.0
        self.tilt_dir = 1.0

        self.sub = self.create_subscription(
            Point, '/ball_detection', self.on_ball, 10)
        self.pub = self.create_publisher(Vector3, '/camera/pan_tilt_angle', 10)
        self.timer = self.create_timer(1.0 / self.rate_hz, self.update)

        self.get_logger().info('gimbal_node started')

    def on_ball(self, msg: Point):
        self.last_ball = (msg.x, msg.y)
        self.last_ball_time = self.get_clock().now()

    def ball_is_visible(self):
        if self.last_ball_time is None:
            return False
        age = (self.get_clock().now() - self.last_ball_time).nanoseconds * 1e-9
        return age < self.lost_timeout

    def update(self):
        dt = 1.0 / self.rate_hz

        if self.ball_is_visible():
            if self.searching:
                self.searching = False
                self.get_logger().info('Ball found, tracking')
            x, y = self.last_ball
            if abs(x) > self.deadband:
                self.pan += self.pan_sign * self.kp_pan * x
            if abs(y) > self.deadband:
                # ball below centre (y > 0) -> tilt down (negative)
                self.tilt -= self.tilt_sign * self.kp_tilt * y
        else:
            if not self.searching:
                self.searching = True
                self.get_logger().info('Ball lost, searching')
            self.search_step(dt)

        self.pan = clamp(self.pan, -self.pan_limit, self.pan_limit)
        self.tilt = clamp(self.tilt, -self.tilt_limit, self.tilt_limit)

        out = Vector3()
        out.x = float(self.pan)
        out.y = float(self.tilt)
        out.z = 0.0
        self.pub.publish(out)

    def search_step(self, dt):
        self.pan += self.pan_dir * self.search_speed * dt
        if self.pan >= self.pan_limit:
            self.pan = self.pan_limit
            self.pan_dir = -1.0
            self.next_tilt_row()
        elif self.pan <= -self.pan_limit:
            self.pan = -self.pan_limit
            self.pan_dir = 1.0
            self.next_tilt_row()

    def next_tilt_row(self):
        self.tilt += self.tilt_dir * self.search_tilt_step
        if self.tilt >= self.tilt_limit:
            self.tilt = self.tilt_limit
            self.tilt_dir = -1.0
        elif self.tilt <= -self.tilt_limit:
            self.tilt = -self.tilt_limit
            self.tilt_dir = 1.0


def main(args=None):
    rclpy.init(args=args)
    node = GimbalNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()