#!/usr/bin/env python3

import sys
import termios
import tty
import time
import select

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class KeyboardTeleop(Node):

    def __init__(self):
        super().__init__('keyboard_teleop')

        self.pub = self.create_publisher(Twist, '/skid_drive/cmd_vel', 10)

        self.linear_speed = 0.5
        self.angular_speed = 1.2

        # Inactivity timeout
        self.timeout = 2.0  # seconds
        self.last_key_time = time.time()

        self.settings = termios.tcgetattr(sys.stdin)

        self.get_logger().info(
            "\nKeyboard teleoperation\n"
            "Robot STOPS if no key is pressed for 2 seconds\n"
            "Controls:\n"
            "  ↑ / w : forward\n"
            "  ↓ / s : backward\n"
            "  ← / a : rotate left\n"
            "  → / d : rotate right\n"
            "  q     : quit\n"
        )

    def get_key_nonblocking(self):
        tty.setraw(sys.stdin.fileno())
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)

        key = None
        if rlist:
            key = sys.stdin.read(1)
            if key == '\x1b':
                key += sys.stdin.read(2)

        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

    def stop_robot(self):
        self.pub.publish(Twist())

    def run(self):
        twist = Twist()

        while rclpy.ok():
            key = self.get_key_nonblocking()
            now = time.time()

            if key:
                self.last_key_time = now

                twist.linear.x = 0.0
                twist.angular.z = 0.0

                if key in ['w', '\x1b[A']:
                    twist.linear.x = self.linear_speed
                elif key in ['s', '\x1b[B']:
                    twist.linear.x = -self.linear_speed
                elif key in ['a', '\x1b[D']:
                    twist.angular.z = -self.angular_speed
                elif key in ['d', '\x1b[C']:
                    twist.angular.z = self.angular_speed
                elif key == 'q':
                    break

                self.pub.publish(twist)

            # 🚨 inactivity safety stop
            elif now - self.last_key_time > self.timeout:
                self.stop_robot()

        self.stop_robot()
        self.get_logger().info("Keyboard teleop stopped")


def main():
    rclpy.init()
    node = KeyboardTeleop()
    node.run()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
