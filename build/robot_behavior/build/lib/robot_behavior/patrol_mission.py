#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import time

class PatrolMission(Node):
    def __init__(self):
        super().__init__('patrol_mission')
        self.navigator = BasicNavigator()
        
        # Subscribe to AI detections
        self.create_subscription(String, '/perception/detected_objects', self.ai_callback, 10)
        
        self.stop_robot = False
        self.get_logger().info('Mission Control Ready. Waiting for Nav2...')

    def ai_callback(self, msg):
        # IF we see a PERSON and we haven't stopped yet...
        if 'person' in msg.data and not self.stop_robot:
            self.get_logger().warn('🚨 PERSON DETECTED! STOPPING ROBOT! 🚨')
            self.stop_robot = True
            self.navigator.cancelTask()

    def set_initial_pose(self):
        # We assume robot starts at 0,0 in Gazebo
        initial_pose = PoseStamped()
        initial_pose.header.frame_id = 'map'
        initial_pose.header.stamp = self.navigator.get_clock().now().to_msg()
        initial_pose.pose.position.x = 0.0
        initial_pose.pose.position.y = 0.0
        initial_pose.pose.orientation.w = 1.0
        self.navigator.setInitialPose(initial_pose)
        
        # DELETE OR COMMENT OUT THIS LINE:
        # self.navigator.waitUntilNav2Active()
        
        # REPLACE WITH THIS:
        self.get_logger().info('Waiting 5 seconds for Nav2 to warm up...')
        time.sleep(5.0)
    def run_patrol(self):
        # Define 4 points for a square patrol
        waypoints = [
            [1.5, 0.0],
            [1.5, 1.5],
            [0.0, 1.5],
            [0.0, 0.0]
        ]
        
        goal_poses = []
        for wp in waypoints:
            pose = PoseStamped()
            pose.header.frame_id = 'map'
            pose.header.stamp = self.navigator.get_clock().now().to_msg()
            pose.pose.position.x = wp[0]
            pose.pose.position.y = wp[1]
            pose.pose.orientation.w = 1.0
            goal_poses.append(pose)

        self.get_logger().info('Starting Patrol...')
        
        # Send the robot to follow these points
        self.navigator.followWaypoints(goal_poses)

        # Monitoring Loop
        while not self.navigator.isTaskComplete():
            
            # Check if AI triggered a stop
            if self.stop_robot:
                self.get_logger().info("Halted due to AI. Waiting 5 seconds...")
                time.sleep(5.0)
                self.get_logger().info("Resuming is not implemented in this simple demo. Exiting.")
                return 

            time.sleep(1.0)
            
        print("Patrol Finished!")

def main():
    rclpy.init()
    mission = PatrolMission()
    mission.set_initial_pose()
    mission.run_patrol()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
