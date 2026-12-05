import rclpy
from rclpy.node import Node

from nav_msgs.msg import Odometry
from std_srvs.srv import Trigger
from example_interfaces.srv import SetBool

import math
import os
import csv


class MappingNode(Node):

    def __init__(self):
        super().__init__('mapping_node')
        self.last_record_time = self.get_clock().now()
        self.record_period = 0.3  # seconds


        # Parameters
        self.declare_parameter('min_distance', 0.20)  # meters
        self.min_distance = self.get_parameter('min_distance').value

        # Internal state
        self.mapping_active = False
        self.points = []
        self.last_point = None

        # Subscriber
        self.create_subscription(
            Odometry,
            '/skid_drive/odometry',
            self.odom_callback,
            10
        )

        # Services
        self.create_service(SetBool, '/start_mapping', self.start_mapping_cb)
        self.create_service(Trigger, '/stop_mapping', self.stop_mapping_cb)
        self.create_service(Trigger, '/save_map_name', self.save_map_cb)

        self.get_logger().info('Mapping node ready.')

    def odom_callback(self, msg):
        if not self.mapping_active:
            return


        now = self.get_clock().now()
        if (now - self.last_record_time).nanoseconds < self.record_period * 1e9:
            return
        

        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y

        if self.last_point is None:
            self.points.append((x, y))
            self.last_point = (x, y)
            self.last_record_time = now
            return

        dx = x - self.last_point[0]
        dy = y - self.last_point[1]
        dist = math.hypot(dx, dy)

        if dist < self.min_distance:
            return
        

        self.points.append((x, y))
        self.last_point = (x, y)
        self.last_record_time = now
            
           

    def start_mapping_cb(self, request, response):
        if request.data:
            self.mapping_active = True
            self.points = []
            self.last_point = None
            self.get_logger().info('Mapping started.')
            response.success = True
            response.message = 'Mapping started.'
        else:
            response.success = False
            response.message = 'Use True to start mapping.'
        return response

    def stop_mapping_cb(self, request, response):
        self.mapping_active = False
        self.get_logger().info(f'Mapping stopped. {len(self.points)} points recorded.')
        response.success = True
        response.message = 'Mapping stopped.'
        return response

    def save_map_cb(self, request, response):
        if not self.points:
            response.success = False
            response.message = 'No points to save.'
            return response

        save_dir = os.path.expanduser('~/PFR_maps')
        os.makedirs(save_dir, exist_ok=True)

        filename = os.path.join(save_dir, 'boundary_map.csv')

        with open(filename, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(['x', 'y'])
            for p in self.points:
                writer.writerow(p)

        self.get_logger().info(f'Map saved to {filename}')
        response.success = True
        response.message = f'Map saved to {filename}'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = MappingNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
