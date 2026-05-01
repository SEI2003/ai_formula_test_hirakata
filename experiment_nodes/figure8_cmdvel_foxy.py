#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time
import math


class Figure8CmdVel(Node):
    def __init__(self):
        super().__init__('figure8_cmdvel')

        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.linear_speed = 0.5
        self.angular_speed = 0.5
        self.straight_distance = 10.0
        self.turn_angle = math.pi / 2

        self.run_experiment()

    def publish_motion(self, linear, angular, duration):
        msg = Twist()
        msg.linear.x = linear
        msg.angular.z = angular

        start = time.time()
        while time.time() - start < duration:
            self.cmd_pub.publish(msg)
            time.sleep(0.05)

        stop = Twist()
        self.cmd_pub.publish(stop)
        time.sleep(0.5)

    def straight(self):
        duration = self.straight_distance / self.linear_speed
        self.publish_motion(self.linear_speed, 0.0, duration)

    def turn_right(self):
        duration = self.turn_angle / self.angular_speed
        self.publish_motion(0.0, -self.angular_speed, duration)

    def turn_left(self):
        duration = self.turn_angle / self.angular_speed
        self.publish_motion(0.0, self.angular_speed, duration)

    def run_experiment(self):
        # 右ループ
        self.straight()
        for _ in range(3):
            self.turn_right()

        # 左ループ
        self.straight()
        for _ in range(3):
            self.turn_left()

        self.get_logger().info("Figure-8 cmd_vel experiment complete.")
        rclpy.shutdown()


def main(args=None):
    rclpy.init(args=args)
    node = Figure8CmdVel()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
