#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import time
import math

class SquareCmdVel(Node):
    def __init__(self):
        super().__init__('square_cmdvel')

        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)

        self.linear_speed = 0.5
        self.angular_speed = 0.5
        self.straight_distance = 10.0
        self.turn_angle = math.pi / 2

        self.run_experiment()

    def publish_cmd(self, linear, angular, duration):
        msg = Twist()
        msg.linear.x = linear
        msg.angular.z = angular

        start = time.time()
        while time.time() - start < duration:
            self.publisher_.publish(msg)
            time.sleep(0.05)

        stop = Twist()
        self.publisher_.publish(stop)
        time.sleep(0.5)

    def run_experiment(self):
        for _ in range(4):
            straight_time = self.straight_distance / self.linear_speed
            turn_time = self.turn_angle / self.angular_speed

            self.publish_cmd(self.linear_speed, 0.0, straight_time)
            self.publish_cmd(0.0, -self.angular_speed, turn_time)

        self.get_logger().info("Square experiment complete.")
        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    node = SquareCmdVel()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
