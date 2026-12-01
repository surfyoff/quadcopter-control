import rclpy
from rclpy.node import Node

def main():
    rclpy.init()
    node = Node('quadcopter_controller')
    node.get_logger().info('Quadcopter controller node has been started.')
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
