import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import math

class ScanDebug(Node):
    def __init__(self):
        super().__init__('scan_debug')
        self.create_subscription(
            LaserScan,
            '/skid_drive/scan',
            self.scan_callback,
            10
        )

    def scan_callback(self, msg):
        finite = [r for r in msg.ranges if not math.isinf(r)]

        self.get_logger().info(
            f"TOTAL RAYS: {len(msg.ranges)} | "
            f"FINITE RAYS: {len(finite)} | "
            f"MIN DIST: {min(finite) if finite else 'NONE'}"
        )

        rclpy.shutdown()

def main():
    rclpy.init()
    rclpy.spin(ScanDebug())

if __name__ == '__main__':
    main()
