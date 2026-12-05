#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class DrawCircleNode(Node):
    def __init__(self):
        super().__init__('draw_circle_node')

        self.cmd_vel_pub = self.create_publisher(Twist, '/skid_drive/cmd_vel', 10)

        # ---- Desired geometry ----
        self.linear_speed = 0.25      # m/s
        self.radius = 1.5             # meters (BIG circle)

        self.angular_speed = self.linear_speed / self.radius

        self.timer = self.create_timer(0.1, self.send_velocity_command)

        self.get_logger().info(
            f"Drawing circle | Radius = {self.radius} m | Diameter = {2*self.radius} m"
        )

    def send_velocity_command(self):
        msg = Twist()
        msg.linear.x = self.linear_speed
        msg.angular.z = self.angular_speed
        self.cmd_vel_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = DrawCircleNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
