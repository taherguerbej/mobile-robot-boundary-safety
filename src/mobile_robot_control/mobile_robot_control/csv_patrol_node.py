#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math
import csv
import os


def normalize_angle(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a < -math.pi:
        a += 2 * math.pi
    return a


class CsvPatrol(Node):

    def __init__(self):
        super().__init__('csv_patrol')

        # ---------------- Parameters ----------------
        self.declare_parameter(
            'csv_path',
            'maps/boundary_map_interpolated.csv'
        )

        self.margin = 1.0          # meters
        self.linear_speed = 0.25
        self.angular_speed = 0.6
        self.yaw_tol = 0.2         # rad
        self.dist_tol = self.margin

        # ---------------- ROS interfaces ----------------
        self.cmd_pub = self.create_publisher(
            Twist, '/skid_drive/cmd_vel', 10
        )

        self.create_subscription(
            Odometry, '/skid_drive/odometry',
            self.odom_cb, 10
        )

        self.timer = self.create_timer(0.05, self.control_loop)

        # ---------------- State ----------------
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.odom_ready = False

        self.state = 'ROTATE_TO_CORNER'
        self.current_corner = 0
        self.turn_start_yaw = None

        # ---------------- Load CSV ----------------
        csv_path = self.get_parameter('csv_path').value
        self.corners = self.load_corners(csv_path)

        self.get_logger().info("CSV Patrol started")
        self.get_logger().info(f"Corners: {self.corners}")

    # --------------------------------------------------

    def load_corners(self, path):
        if not os.path.exists(path):
            raise FileNotFoundError(path)

        xs, ys = [], []

        with open(path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                xs.append(float(row['x']))
                ys.append(float(row['y']))

        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)

        xmin += self.margin
        xmax -= self.margin
        ymin += self.margin
        ymax -= self.margin

        return [
            (xmin, ymin),
            (xmax, ymin),
            (xmax, ymax),
            (xmin, ymax)
        ]

    # --------------------------------------------------

    def odom_cb(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

        q = msg.pose.pose.orientation
        siny = 2 * (q.w * q.z + q.x * q.y)
        cosy = 1 - 2 * (q.y*q.y + q.z*q.z)
        self.yaw = math.atan2(siny, cosy)

        self.odom_ready = True

    # --------------------------------------------------

    def control_loop(self):
        if not self.odom_ready:
            return

        tx, ty = self.corners[self.current_corner]
        dx = tx - self.x
        dy = ty - self.y

        dist = math.hypot(dx, dy)
        desired_yaw = math.atan2(dy, dx)
        yaw_error = normalize_angle(desired_yaw - self.yaw)

        cmd = Twist()

        # ---------------- ROTATE TO FACE CORNER ----------------
        if self.state == 'ROTATE_TO_CORNER':
            if abs(yaw_error) > self.yaw_tol:
                cmd.angular.z = max(
                    min(self.angular_speed * yaw_error, 1.0),
                    -1.0
                )
            else:
                self.state = 'MOVE_FORWARD'

        # ---------------- MOVE FORWARD ----------------
        elif self.state == 'MOVE_FORWARD':
            if dist > self.dist_tol:
                cmd.linear.x = self.linear_speed
            else:
                self.state = 'TURN_90'
                self.turn_start_yaw = self.yaw

        # ---------------- TURN 90 DEG ----------------
        elif self.state == 'TURN_90':
            turned = abs(normalize_angle(self.yaw - self.turn_start_yaw))
            if turned < math.pi / 2:
                cmd.angular.z = self.angular_speed
            else:
                self.current_corner = (self.current_corner + 1) % 4
                self.state = 'ROTATE_TO_CORNER'

        self.cmd_pub.publish(cmd)


def main():
    rclpy.init()
    node = CsvPatrol()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
