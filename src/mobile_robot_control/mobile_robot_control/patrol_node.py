#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool
import csv
import os


class PatrolNode(Node):

    def __init__(self):
        super().__init__('patrol_node')

        # ---------------- PARAMETERS ----------------
        self.declare_parameter('csv_path', '')
        csv_path = self.get_parameter('csv_path').value

        if not csv_path or not os.path.exists(csv_path):
            self.get_logger().error(f"CSV file not found: {csv_path}")
            raise RuntimeError("Invalid CSV path")

        # ---------------- LOAD CSV ----------------
        xs, ys = self.load_csv(csv_path)

        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)

        width = xmax - xmin
        height = ymax - ymin

        safe_diameter = min(width, height)
        self.radius = safe_diameter / 2.0 + 1.0

        # ---------------- MOTION ----------------
        self.linear_speed = 0.4
        self.angular_speed = self.linear_speed / self.radius

        # ---------------- STATE ----------------
        self.enabled = True   # 👈 controlled by other node

        # ---------------- ROS INTERFACES ----------------
        self.cmd_pub = self.create_publisher(
            Twist,
            '/skid_drive/cmd_vel',
            10
        )

        self.enable_sub = self.create_subscription(
            Bool,
            '/patrol/enable',
            self.enable_callback,
            10
        )

        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info("Patrol node started — waiting for enable signal")

    # ------------------------------------------------
    def load_csv(self, path):
        xs, ys = [], []
        with open(path, newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                xs.append(float(row['x']))
                ys.append(float(row['y']))
        return xs, ys

    # ------------------------------------------------
    def enable_callback(self, msg: Bool):
        self.enabled = msg.data
        if not self.enabled:
            self.stop_robot()
            self.get_logger().warn("Patrol DISABLED by external node")
        else:
            self.get_logger().info("Patrol ENABLED")

    # ------------------------------------------------
    def control_loop(self):
        if not self.enabled:
            return

        msg = Twist()
        msg.linear.x = self.linear_speed
        msg.angular.z = self.angular_speed
        self.cmd_pub.publish(msg)

    # ------------------------------------------------
    def stop_robot(self):
        stop = Twist()
        stop.linear.x = 0.0
        stop.angular.z = 0.0
        self.cmd_pub.publish(stop)


def main():
    rclpy.init()
    rclpy.spin(PatrolNode())
    rclpy.shutdown()


if __name__ == '__main__':
    main()
