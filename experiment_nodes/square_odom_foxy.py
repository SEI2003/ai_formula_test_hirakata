#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math
import time

# QuaternionからYaw角（2D姿勢角）を計算
def quaternion_to_yaw(q):
    siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
    cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny_cosp, cosy_cosp)


# 角度を-π〜πに正規化
def normalize_angle(angle):
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle

class SquareOdom(Node):
    def __init__(self):
        super().__init__('square_odom')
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

        # 前進速度 [m/s]
        self.linear_speed = 0.5
        # 角速度 [rad/s]（その場旋回時未使用）
        self.angular_speed = 0.5
        # 直線距離 [m]
        self.straight_distance = 10.0
        # 曲がる角度 [rad]（90度）
        self.turn_angle = math.pi / 2
        # 曲率半径 [m]
        self.curve_radius = 5.0

        self.timer = self.create_timer(1.0, self.start_experiment)
        self.started = False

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
            # odom更新
            rclpy.spin_once(self, timeout_sec=0.01)
        self.stop_robot()

    # 半径5mで90度右旋回
    def rotate_right_curve(self, angle):
        start_yaw = self.current_yaw

        # ω = v / R
        curve_angular = self.linear_speed / self.curve_radius

        while rclpy.ok():
            delta = normalize_angle(start_yaw - self.current_yaw)

            if abs(delta) >= angle:
                break

            self.publish_velocity(self.linear_speed, -curve_angular)

            # odom更新
            rclpy.spin_once(self, timeout_sec=0.01)

        self.stop_robot()

    def run_experiment(self):
        for i in range(4):
            self.get_logger().info(f"Lap {i+1}/4")
            self.move_straight(self.straight_distance)
            self.rotate_right_curve(self.turn_angle)
        self.get_logger().info("Square odom experiment complete.")
        rclpy.shutdown()

    def start_experiment(self):
        if self.started or not self.odom_ready:
            return

        self.started = True
        self.timer.cancel()
        self.run_experiment()


def main(args=None):
    rclpy.init(args=args)
    node = SquareOdom()
    rclpy.spin(node)


if __name__ == '__main__':
    main()