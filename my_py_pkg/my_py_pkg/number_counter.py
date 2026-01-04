#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from example_interfaces.msg import Int64
from my_interfaces.srv import ResetCounter

class NumberCounterNode(Node):

    def __init__(self):
        super().__init__('number_counter')
        self.counter = 0
        self.number_subscriber = self.create_subscription(Int64, 'number', self.callback_number, 10)
        self.reset_counter = self.create_service(ResetCounter, 'reset_counter', self.callback_reset_counter)
        self.get_logger().info('Number counter has been started')

    def callback_reset_counter(self, request: ResetCounter.Request, response: ResetCounter.Response ):

        # Let’s say we want to add those two validation rules: the reset value must
        # be a positive number, and it cannot be higher than the current counter
        # value.
        if request.reset_value < 0:
            response.success = False
            response.message = "Cannot reset counter to negative value"
        elif request.reset_value > self.counter:
            response.success = False
            response.message = "Reset value must be lower than current counter value"
            pass
        else:
            self.counter = request.reset_value
            self.get_logger().info("Reset counter to " + str(self.counter))
            response.success = True
            response.message = "Success"
        return response

    def callback_number(self, msg: Int64):
        number = msg.data
        self.counter += number
        self.get_logger().info('counter: ' + str(self.counter))



def main(args=None):
    rclpy.init(args=args)
    node = NumberCounterNode()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == '__main__':
    main()