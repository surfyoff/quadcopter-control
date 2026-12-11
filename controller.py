#gz sim -r multicopter_velocity_control.sdf
'''ros2 run ros_gz_bridge parameter_bridge \
  /model/x3/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry \
  /X3/gazebo/command/twist@geometry_msgs/msg/Twist]gz.msgs.Twist'''


import rclpy
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist

def odometry_callback(msg, node):
    z = msg.pose.pose.position.z
    node.get_logger().info(f'Current altitude: {z:.2f} m')

def velocity_push(velocityz, publisher):
    velocity_msg = Twist()

    velocity_msg.linear.z = velocityz

    publisher.publish(velocity_msg)

def main():
    rclpy.init()
    node = rclpy.create_node('quadcopter_controller')
    node.get_logger().info('Quadcopter controller node has been started.')

    twist_publisher = node.create_publisher(Twist, '/X3/gazebo/command/twist', 10)

    vel_z = 0.5

    node.create_timer(0.1, lambda: velocity_push(vel_z , twist_publisher))

    node.create_subscription(Odometry, '/model/x3/odometry', lambda msg: odometry_callback(msg, node), 10)

    
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
