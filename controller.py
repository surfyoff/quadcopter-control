#gz sim -r multicopter_velocity_control.sdf


import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry

def odometry_callback(msg, node):
    z = msg.pose.pose.position.z
    node.get_logger().info(f'Current altitude: {z:.2f} m')

def main():
    rclpy.init()
    node = Node('quadcopter_controller')
    node.get_logger().info('Quadcopter controller node has been started.')
    node.create_subscription(Odometry, '/model/x3/odometry', lambda msg: odometry_callback(msg, node), 10)
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
