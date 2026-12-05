#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool
import math
import time


class BoundaryHoleDetector(Node):

    def __init__(self):
        super().__init__('boundary_hole_detector')

        # ---------------- PARAMETERS ----------------
        self.freeze_time = 3.0          # seconds
        self.cooldown_time = 1.0        # seconds
        self.max_holes = 3              # 👈 escalation threshold

        self.window_half_width = 5
        self.no_hit_ratio_threshold = 0.7
        self.consecutive_required = 3
        self.hole_distance_threshold = 3.0

        # ---------------- STATE ----------------
        self.state = "RUNNING"          # RUNNING | FREEZE | COOLDOWN | STOPPED
        self.hole_counter = 0           # confirmed holes
        self.temp_counter = 0           # consecutive scan counter

        self.freeze_start_time = None
        self.cooldown_start_time = None

        self.robot_moving = False

        # ---------------- ROS INTERFACES ----------------
        self.create_subscription(
            LaserScan,
            '/skid_drive/scan',
            self.scan_callback,
            10
        )

        self.create_subscription(
            Twist,
            '/skid_drive/cmd_vel',
            self.cmd_callback,
            10
        )

        self.enable_pub = self.create_publisher(
            Bool,
            '/patrol/enable',
            10
        )

        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info(
            "Boundary Hole Detector started "
            "(counter + permanent stop after 3 holes)"
        )

    # --------------------------------------------------
    def cmd_callback(self, msg: Twist):
        self.robot_moving = (
            abs(msg.linear.x) > 0.01 or abs(msg.angular.z) > 0.01
        )

    # --------------------------------------------------
    def scan_callback(self, msg: LaserScan):

        # Do nothing if permanently stopped
        if self.state == "STOPPED":
            return

        # Ignore scans during freeze or cooldown
        if self.state != "RUNNING" or not self.robot_moving:
            self.temp_counter = 0
            return

        n = len(msg.ranges)
        if n == 0:
            return

        center = n // 2
        k = self.window_half_width
        window = msg.ranges[max(center - k, 0):min(center + k + 1, n)]

        max_range = (
            msg.range_max if msg.range_max > 0 else self.hole_distance_threshold
        )

        no_hit = sum(
            1 for r in window
            if not math.isfinite(r) or r > 0.9 * max_range
        )

        ratio = no_hit / len(window)

        if ratio >= self.no_hit_ratio_threshold:
            self.temp_counter += 1
        else:
            self.temp_counter = 0

        if self.temp_counter >= self.consecutive_required:
            self.temp_counter = 0
            self.confirm_hole()

    # --------------------------------------------------
    def confirm_hole(self):
        self.hole_counter += 1

        self.get_logger().warn(
            f"🚨 HOLE #{self.hole_counter} detected"
        )

        # Escalation condition
        if self.hole_counter > self.max_holes:
            self.permanent_stop()
        else:
            self.start_freeze()

    # --------------------------------------------------
    def start_freeze(self):
        self.state = "FREEZE"
        self.freeze_start_time = time.time()

        # Stop robot
        self.enable_pub.publish(Bool(data=False))

    # --------------------------------------------------
    def permanent_stop(self):
        self.state = "STOPPED"

        self.enable_pub.publish(Bool(data=False))

        self.get_logger().error(
            "🛑 TOO MANY HOLES → ROBOT STOPPED PERMANENTLY and Reporting"
        )

    # --------------------------------------------------
    def control_loop(self):

        now = time.time()

        if self.state == "FREEZE":
            if now - self.freeze_start_time >= self.freeze_time:
                self.enable_pub.publish(Bool(data=True))
                self.state = "COOLDOWN"
                self.cooldown_start_time = now
                self.get_logger().info("▶ Resume patrol (cooldown)")

        elif self.state == "COOLDOWN":
            if now - self.cooldown_start_time >= self.cooldown_time:
                self.state = "RUNNING"
                self.get_logger().info(" Hole detection re-enabled")

    # --------------------------------------------------


def main():
    rclpy.init()
    node = BoundaryHoleDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
