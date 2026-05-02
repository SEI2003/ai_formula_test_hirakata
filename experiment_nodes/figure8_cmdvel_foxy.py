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

        # 前進速度 [m/s]
        self.linear_speed = 0.5

        # 直線距離 [m]
        self.straight_distance = 5.0

        # 旋回角度 [rad]
        self.turn_angle = math.pi / 2

        # 曲率半径 [m]
        self.curve_radius = 5.0

        self.run_experiment()

    def publish_motion(self, linear, angular, duration):
        msg = Twist()
        msg.linear.x = linear
        msg.angular.z = angular

        start = time.time()

        while time.time() - start < duration:
            self.cmd_pub.publish(msg)
            time.sleep(0.05)  # 約20Hz

        stop = Twist()
        self.cmd_pub.publish(stop)
        time.sleep(0.5)

    def straight(self):
        duration = self.straight_distance / self.linear_speed
        self.publish_motion(self.linear_speed, 0.0, duration)

    def turn_right_curve(self):
        # ω = v / R
        curve_angular = self.linear_speed / self.curve_radius
        duration = self.turn_angle / curve_angular
        self.publish_motion(self.linear_speed, -curve_angular, duration)

    def turn_left_curve(self):
        # ω = v / R
        curve_angular = self.linear_speed / self.curve_radius
        duration = self.turn_angle / curve_angular
        self.publish_motion(self.linear_speed, curve_angular, duration)

    def run_experiment(self):
        self.straight()
        for i in range(3):
            self.get_logger().info(f"Right curve {i+1}/3")
            self.turn_right_curve()
        self.straight()

        for i in range(3):
            self.get_logger().info(f"Left curve {i+1}/3")
            self.turn_left_curve()

        self.get_logger().info("Figure-8 cmd_vel experiment complete.")

        rclpy.shutdown()


def main(args=None):
    rclpy.init(args=args)
    node = Figure8CmdVel()
    rclpy.spin(node)


if __name__ == '__main__':
    main()