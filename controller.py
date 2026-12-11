#gz sim -r multicopter_velocity_control.sdf
'''ros2 run ros_gz_bridge parameter_bridge \
  /model/x3/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry \
  /X3/gazebo/command/twist@geometry_msgs/msg/Twist]gz.msgs.Twist'''


import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from geometry_msgs.msg import Twist
from rclpy.signals import SignalHandlerOptions


class QuadcopterController(Node):
    def __init__(self):
        super().__init__("quad_node")
        self.current_odometry = None
        self.target_z = 2.0
        self.kp = 0.5

        self.create_subscription(Odometry, '/model/x3/odometry', self.on_odom, 10)
        self.publisher = self.create_publisher(Twist, '/X3/gazebo/command/twist', 10)

        self.create_timer(0.1, self.on_timer)
        
    def on_odom(self, msg):
        self.current_odometry = msg
        

    def on_timer(self):
        if self.current_odometry is None:
            self.get_logger().info('No odometry yet...')
            return
        velocity_z = self.kp*(self.target_z - self.current_odometry.pose.pose.position.z)
        velocity_z = max(-1.0, min(1.0, velocity_z))

        vel = Twist()
        vel.linear.z = velocity_z

        self.publisher.publish(vel)
        self.get_logger().info(f'z={self.current_odometry.pose.pose.position.z:.2f} vz={velocity_z:.2f}', throttle_duration_sec=1.0)
        


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = QuadcopterController()
    

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.publisher.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
