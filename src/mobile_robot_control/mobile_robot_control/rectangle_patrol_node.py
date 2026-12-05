#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math


class RectanglePatrol(Node):

    def __init__(self):
        super().__init__('rectangle_patrol')

        self.cmd_pub = self.create_publisher(Twist, '/skid_drive/cmd_vel', 10)
        self.create_subscription(Odometry, '/skid_drive/odometry', self.odom_cb, 10)

        # Rectangle
        self.side_length = 4.0
        self.turn_angle = math.pi / 2

        # Speeds
        self.linear_speed = 0.25
        self.angular_speed = 0.5

        # Tolerances
        self.dist_tol = 0.05      # meters
        self.angle_tol = 0.03     # radians (~2°)

        # State machine
        self.state = 'FORWARD'
        self.start_x = None
        self.start_y = None
        self.start_yaw = None

        # Pose
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0

        self.timer = self.create_timer(0.05, self.control_loop)

        self.get_logger().info("Rectangle patrol (STABLE) started")

    # --------------------------------------------------

    def odom_cb(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation
        siny = 2 * (q.w * q.z + q.x * q.y)
        cosy = 1 - 2 * (q.y * q.y + q.z * q.z)
        self.yaw = math.atan2(siny, cosy)

    # --------------------------------------------------

    def control_loop(self):
        twist = Twist()

        # ================= FORWARD =================
        if self.state == 'FORWARD':
            if self.start_x is None:
                self.start_x = self.x
                self.start_y = self.y

            dist = math.hypot(self.x - self.start_x, self.y - self.start_y)

            if dist < self.side_length - self.dist_tol:
                twist.linear.x = self.linear_speed
            else:
                self.state = 'STOP_AFTER_FORWARD'
                self.stop_robot()

        # ================= STOP =================
        elif self.state == 'STOP_AFTER_FORWARD':
            self.start_yaw = self.yaw
            self.start_x = None
            self.start_y = None
            self.state = 'TURN'

        # ================= TURN =================
        elif self.state == 'TURN':
            turned = abs(self.normalize(self.yaw - self.start_yaw))

            if turned < self.turn_angle - self.angle_tol:
                twist.angular.z = -self.angular_speed
            else:
                self.state = 'STOP_AFTER_TURN'
                self.stop_robot()

        # ================= STOP =================
        elif self.state == 'STOP_AFTER_TURN':
            self.start_yaw = None
            self.state = 'FORWARD'

        self.cmd_pub.publish(twist)

    # --------------------------------------------------

    def stop_robot(self):
        self.cmd_pub.publish(Twist())

    def normalize(self, a):
        while a > math.pi:
            a -= 2 * math.pi
        while a < -math.pi:
            a += 2 * math.pi
        return a


def main():
    rclpy.init()
    node = RectanglePatrol()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
