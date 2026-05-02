#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math
import time


def quaternion_to_yaw(q):
    siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
    cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny_cosp, cosy_cosp)

def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle


class Figure8Odom(Node):
    def __init__(self):
        super().__init__('figure8_odom')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_yaw = 0.0
        self.odom_ready = False

        self.linear_speed = 0.5
        self.angular_speed = 0.5
        self.straight_distance = 5.0
        self.turn_angle = math.pi / 2

        self.curve_radius = 5.0

        self.started = False
        self.timer = self.create_timer(1.0, self.start_experiment)

    def odom_callback(self, msg):
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        self.current_yaw = quaternion_to_yaw(msg.pose.pose.orientation)
        self.odom_ready = True

    def publish_velocity(self, linear, angular):
        msg = Twist()
        msg.linear.x = linear
        msg.angular.z = angular
        self.cmd_pub.publish(msg)

    def stop_robot(self):
        self.publish_velocity(0.0, 0.0)
        time.sleep(0.5)

    def move_straight(self, distance):
        start_x = self.current_x
        start_y = self.current_y

        while rclpy.ok():
            dx = self.current_x - start_x
            dy = self.current_y - start_y
            traveled = math.sqrt(dx * dx + dy * dy)

            if traveled >= distance:
                break

            self.publish_velocity(self.linear_speed, 0.0)
            rclpy.spin_once(self, timeout_sec=0.01)

        self.stop_robot()

    def rotate_curve(self, angle, direction='right'):
        start_yaw = self.current_yaw

        # ω = v / R
        curve_angular = self.linear_speed / self.curve_radius

        while rclpy.ok():
            if direction == 'right':
                delta = normalize_angle(start_yaw - self.current_yaw)
                angular = -curve_angular
            else:
                delta = normalize_angle(self.current_yaw - start_yaw)
                angular = curve_angular

            if abs(delta) >= angle:
                break

            self.publish_velocity(self.linear_speed, angular)
            rclpy.spin_once(self, timeout_sec=0.01)

        self.stop_robot()

    def run_experiment(self):
        self.get_logger().info("Starting Figure-8 experiment")

        self.move_straight(self.straight_distance)
        for i in range(3):
            self.get_logger().info(f"Right curve {i+1}/3")
            self.rotate_curve(self.turn_angle, 'right')

        self.move_straight(self.straight_distance)
        for i in range(3):
            self.get_logger().info(f"Left curve {i+1}/3")
            self.rotate_curve(self.turn_angle, 'left')

        self.get_logger().info("Figure-8 odom experiment complete.")

        self.get_logger().info(
            f"Final Pose -> x: {self.current_x:.3f}, y: {self.current_y:.3f}, yaw: {math.degrees(self.current_yaw):.2f} deg"
        )


        rclpy.shutdown()

    def start_experiment(self):
        if self.started or not self.odom_ready:
            return

        self.started = True
        self.timer.cancel()
        self.run_experiment()


def main(args=None):
    rclpy.init(args=args)
    node = Figure8Odom()
    rclpy.spin(node)

if __name__ == '__main__':
    main()