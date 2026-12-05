#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, PointCloud
from geometry_msgs.msg import Point32
from std_msgs.msg import Header
import math

class LidarToPointCloud(Node):
    def __init__(self):
        super().__init__("lidar_to_pointcloud")

        # Subscribe to the LiDAR topic coming from Gazebo through the bridge
        self.create_subscription(
            LaserScan,
            "/skid_drive/scan",        # CORRECT TOPIC
            self.laser_callback,
            10
        )

        # Publish the generated PointCloud
        self.publisher_ = self.create_publisher(
            PointCloud,
            "/lidar_scan",
            10
        )

        self.get_logger().info("LidarToPointCloud node started.")

    def laser_callback(self, msg: LaserScan):
        # Log at 1 Hz to verify the node receives data
        self.get_logger().info(
            "Converting LaserScan → PointCloud...",
            throttle_duration_sec=1.0
        )

        cloud = PointCloud()

        # Copy header from LaserScan
        cloud.header = Header()
        cloud.header.stamp = msg.header.stamp
        cloud.header.frame_id = msg.header.frame_id  # Usually "skid_drive/lidar"

        pts = []
        angle = msg.angle_min

        for r in msg.ranges:
            if math.isfinite(r):      # Skip inf/nan
                x = r * math.cos(angle)
                y = r * math.sin(angle)
                z = 0.0               # 2D Lidar → z = 0
                pts.append(Point32(x=x, y=y, z=z))

            angle += msg.angle_increment

        cloud.points = pts
        self.publisher_.publish(cloud)


def main(args=None):
    rclpy.init(args=args)
    node = LidarToPointCloud()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()

