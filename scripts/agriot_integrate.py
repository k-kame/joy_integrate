#!/usr/bin/env python
# -*- coding: utf-8 -*-

################################################################################
# agriot_integrate
# manual control node for turtlebot3 based robot "Agriot"
################################################################################

import rospy, std_msgs
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Joy

DT = 10         # sleep rate [msec]
T_INTWRVAL = 0.1  # interval for main loop [sec]

pub_cmd_vel_target = Twist()

BURGER_MAX_LIN_VEL = 0.22
BURGER_MAX_ANG_VEL = 2.84

# WAFFLE_MAX_LIN_VEL = 0.26
# WAFFLE_MAX_ANG_VEL = 1.82

# LIN_VEL_STEP_SIZE = 0.01
# ANG_VEL_STEP_SIZE = 0.1

LIN_THRESHOLD = 0.65
ANG_THRESHOLD = 0.65

msg = """
Control Your TurtleBot3 by dual shock!
---------------------------
key assigns:

analog L : Front / Back
analog R : Left  / Right
R2       : Stop
"""

msg_wrong = """
Wrong key is pushed
"""

class agriot_integrate():
    def __init__(self):
        self.sub_joy = rospy.Subscriber('/joy', Joy, self.callback)
        self.pub_vel = rospy.Publisher('cmd_vel_target', Twist, queue_size=10)

        self.turtlebot3_model = rospy.get_param("model", "burger")

        # self.status = 0
        self.target_linear_vel   = 0.0
        self.target_angular_vel  = 0.0
        self.control_linear_vel  = 0.0
        self.control_angular_vel = 0.0

        print(msg)

    def callback(self, joy):

        sum_axes = joy.axes[0] + joy.axes[1] + joy.axes[3] + joy.axes[4] + joy.axes[6] + joy.axes[7] 
        
        analog_left_fb  = joy.axes[1]
        # analog_left_lr  = joy.axes[0]
        # analog_right_fb = joy.axes[4]
        analog_right_lr = joy.axes[3]
        # cross_lr        = joy.axes[6]
        # cross_fb        = joy.axes[7]
        # analog_l2       = joy.axes[2]
        # analog_r2       = joy.axes[5]

        # button_x        = joy.buttons[0]
        # button_o        = joy.buttons[1]
        # button_tri      = joy.buttons[2]
        # button_sq       = joy.buttons[3]
        # button_l1       = joy.buttons[4]
        # button_r1       = joy.buttons[5]
        button_l2       = joy.buttons[6]
        # button_r2       = joy.buttons[7]
        # button_share    = joy.buttons[8]
        # button_opt      = joy.buttons[9]
        # button_ps       = joy.buttons[10]
        # button_l        = joy.buttons[11]
        # button_r        = joy.buttons[12]

        # stop or neutral
        if button_l2 == 1 or sum_axes == 0:
            self.target_linear_vel   = 0.0
            self.control_linear_vel  = 0.0
            self.target_angular_vel  = 0.0
            self.control_angular_vel = 0.0
        else:
            self.target_linear_vel = self.calc_vels(analog_left_fb)
            self.target_angular_vel = self.calc_ang(analog_right_lr)

        # if self.status == 20 :
        #     print(msg)
        #     self.status = 0

        # pub_cmd_vel_target = Twist()

        # self.control_linear_vel = self.makeSimpleProfile(self.control_linear_vel, self.target_linear_vel, (LIN_VEL_STEP_SIZE/2.0))
        # twist.linear.x = self.control_linear_vel
        pub_cmd_vel_target.linear.x = self.target_linear_vel
        pub_cmd_vel_target.linear.y = 0.0
        pub_cmd_vel_target.linear.z = 0.0

        # self.control_angular_vel = self.makeSimpleProfile(self.control_angular_vel, self.target_angular_vel, (ANG_VEL_STEP_SIZE/2.0))
        pub_cmd_vel_target.angular.x = 0.0
        pub_cmd_vel_target.angular.y = 0.0
        pub_cmd_vel_target.angular.z = self.target_angular_vel
        # twist.angular.z = self.control_angular_vel

        # self.pub_vel.publish(twist)

    def calc_vels(self, analog_fb):
        vel = analog_fb * BURGER_MAX_LIN_VEL
        return vel

    def calc_ang(self, analog_lr):
        ang = analog_lr * BURGER_MAX_ANG_VEL
        return ang

    # def vels(self, target_linear_vel, target_angular_vel):
    #     return "currently:\tlinear vel %s\t angular vel %s " % (target_linear_vel,target_angular_vel)

    # def makeSimpleProfile(self, output, input, slop):
    #     if input > output:
    #         output = min( input, output + slop )
    #     elif input < output:
    #         output = max( input, output - slop )
    #     else:
    #         output = input

    #     return output

    # def constrain(self, input, low, high):
    #     if input < low:
    #       input = low
    #     elif input > high:
    #       input = high
    #     else:
    #       input = input

    #     return input

    # def checkLinearLimitVelocity(self, vel):
    #     if self.turtlebot3_model == "burger":
    #       vel = self.constrain(vel, -BURGER_MAX_LIN_VEL, BURGER_MAX_LIN_VEL)
    #     # elif self.turtlebot3_model == "waffle" or self.turtlebot3_model == "waffle_pi":
    #     #   vel = self.constrain(vel, -WAFFLE_MAX_LIN_VEL, WAFFLE_MAX_LIN_VEL)
    #     else:
    #       vel = self.constrain(vel, -BURGER_MAX_LIN_VEL, BURGER_MAX_LIN_VEL)

    #     return vel

    # def checkAngularLimitVelocity(self, vel):
    #     if self.turtlebot3_model == "burger":
    #       vel = self.constrain(vel, -BURGER_MAX_ANG_VEL, BURGER_MAX_ANG_VEL)
    #     # elif self.turtlebot3_model == "waffle" or self.turtlebot3_model == "waffle_pi":
    #     #   vel = self.constrain(vel, -WAFFLE_MAX_ANG_VEL, WAFFLE_MAX_ANG_VEL)
    #     else:
    #       vel = self.constrain(vel, -BURGER_MAX_ANG_VEL, BURGER_MAX_ANG_VEL)

    #     return vel

    #  main loop ==================================================
    def run(self):
        rate = rospy.Rate(DT)
        tb = rospy.get_time()   # [sec]

        while not rospy.is_shutdown():
            if rospy.get_time() -tb > T_INTWRVAL:    
                tb = rospy.get_time()
                # --------------------
                # ここに命令を書く
                # --------------------
                self.pub_vel.publish(pub_cmd_vel_target)
                # --------------------               

            rate.sleep()


if __name__=="__main__":
    # node の初期化
    rospy.init_node('agriot_integrate', log_level=rospy.DEBUG)
    agriot_integrate = agriot_integrate()

    agriot_integrate.run()
