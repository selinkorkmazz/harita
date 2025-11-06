#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import PoseStamped
import time
import math

def position_publisher():
    rospy.init_node('position_publisher', anonymous=True)
    pub = rospy.Publisher('robot_position', PoseStamped, queue_size=10)
    rate = rospy.Rate(1) # 1 Hz

    latitude = 40.988229  # Başlangıç enlemi (İstanbul Kadıköy civarı)
    longitude = 29.033621 # Başlangıç boylamı
    altitude = 0.0

    step = 0.0001 # Her adımda konum değişikliği
    counter = 0

    rospy.loginfo("Position Publisher Started.")

    while not rospy.is_shutdown():
        pose_msg = PoseStamped()
        pose_msg.header.stamp = rospy.Time.now()
        pose_msg.header.frame_id = "map"

        # Basit bir simülasyon: ileri geri hareket
        if counter % 20 < 10: # 10 adım ileri, 10 adım geri
            latitude += step
            longitude += step * 0.5
        else:
            latitude -= step
            longitude -= step * 0.5

        # Harita kütüphaneleri genellikle (lat, lon) bekler.
        # ROS'ta Pose.position genellikle (x, y, z) olarak kullanılır.
        # Biz burada y'yi enlem, x'i boylam olarak yorumlayacağız.
        pose_msg.pose.position.y = latitude
        pose_msg.pose.position.x = longitude
        pose_msg.pose.position.z = altitude

        # Basit bir oryantasyon simülasyonu (isteğe bağlı)
        pose_msg.pose.orientation.w = 1.0
        pose_msg.pose.orientation.x = 0.0
        pose_msg.pose.orientation.y = 0.0
        pose_msg.pose.orientation.z = 0.0

        pub.publish(pose_msg)
        rospy.loginfo(f"Published: Lat {latitude:.6f}, Lon {longitude:.6f}")
        counter += 1
        rate.sleep()

if __name__ == '__main__':
    try:
        position_publisher()
    except rospy.ROSInterruptException:
        pass