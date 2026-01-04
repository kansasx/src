#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from turtlesim.srv import SetPen
from my_interfaces.srv import TurtleState

class MyTurtleController(Node):

    def __init__(self) -> None:
        super().__init__('turtle_controller')

        # declare parameters
        self.declare_parameter('colour_1', [225, 0, 0])
        self.declare_parameter('colour_2', [0, 225, 0])
        self.declare_parameter('turtle_velocity', 1.0)

        # get the values of the parameters
        self.left_side_colour = self.get_parameter('colour_1').value
        self.right_side_colour = self.get_parameter('colour_2').value
        self.turtle_velocity = self.get_parameter('turtle_velocity').value

        # Create an attribute to keep track of turtle state
        self.state = False
        self.previous_x = 0

        # create the publisher to publish on the topic 'turtle1/cmd_vel'
        self.control_pub = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)

        # create a subscriber to listen or subscribe to the topic 'turtle1/cmd_vel'
        self.control_sub = self.create_subscription(Pose, 'turtle1/pose', self.controller_callback, 10)

        # create the activate service server
        self.activate_controller = self.create_service(TurtleState, 'activate_turtle', self.callback_turtle_activator)

        # create the service client
        self.set_pen_client = self.create_client(SetPen, 'turtle1/set_pen')
        self.get_logger().info('turtle controller node started')


    def callback_turtle_activator(self, request: TurtleState.Request, response: TurtleState.Response):
        state = request.state
        if state == self.state:
            response.success = False
            response.message = 'Turtle is in the state requested to be changed to'
        else: 
            self.state = state
            response.success = True
            response.message = 'Turtle state has been chaneged successfully'

        return response
        

    def callback_set_pen(self, color: list):
        while not self.set_pen_client.wait_for_service(1.0):
            self.get_logger().warn("Waiting for service...")
        request = SetPen.Request()
        request.r = color[0]
        request.b = color[1]
        request.g = color[2]
        future = self.set_pen_client.call_async(request)
        future.add_done_callback(self.callback_set_pen_response)
   
    def callback_set_pen_response(self, future):
        self.get_logger().info("Successfully changed pen color")

    

    
    def controller_callback(self, msg: Pose):
        x = msg.x
        data = Twist()
        if x < 5.5:
            data.linear.x = self.turtle_velocity
            data.angular.z = self.turtle_velocity
        else: 
            data.linear.x = 2 * self.turtle_velocity # type: ignore
            data.angular.z = 2 * self.turtle_velocity # type: ignore
        if self.state:
            self.control_pub.publish(data)

        if x > 5.5 and self.previous_x <= 5.5:
            self.previous_x = x
            self.get_logger().info("Set color to red.")
            self.callback_set_pen(self.right_side_colour) # type: ignore
        elif x <= 5.5 and self.previous_x > 5.5:
            self.previous_x = x
            self.get_logger().info("Set color to green.")
            self.callback_set_pen(self.left_side_colour) # type: ignore


def main(args=None):
    rclpy.init(args=args)
    node = MyTurtleController()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()