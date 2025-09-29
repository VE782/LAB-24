#!/usr/bin/env python3

import rospy
from std_msgs.msg import String
import serial
import time
import sys

# กำหนดค่าพอร์ต Serial และ Baud Rate
SERIAL_PORT = '/dev/ttyACM0'
BAUD_RATE = 9600  # ควรตรงกับที่ตั้งค่าใน Arduino Sketch

class ArduinoCommunicator:
    """
    ROS Node ที่ทำหน้าที่รับข้อความจาก /box และส่งข้อมูลผ่าน Serial ไปยัง Arduino
    """
    def __init__(self):
        # 1. ตั้งค่าการเชื่อมต่อ Serial
        self.ser = None
        try:
            self.ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
            # รอสักครู่เพื่อให้ Arduino รีเซ็ตและเปิดพอร์ต
            time.sleep(2) 
            rospy.loginfo(f"Successfully connected to Arduino on {SERIAL_PORT} at {BAUD_RATE} baud.")
        except serial.SerialException as e:
            rospy.logerr(f"ERROR: Could not open serial port {SERIAL_PORT}. Check connection and permissions. Details: {e}")
            # ออกจากระบบหากการเชื่อมต่อล้มเหลว
            sys.exit(1) 

        # 2. เริ่มต้น ROS Node
        rospy.init_node('arduino', anonymous=True)

        # 3. สร้าง Subscriber
        rospy.Subscriber('/box', String, self.callback)

    def callback(self, msg):
        """
        เมธอด Callback เมื่อได้รับข้อความจาก Topic /box
        """
        # รับข้อมูลและแปลงเป็นตัวพิมพ์เล็กเพื่อเปรียบเทียบ
        incoming_data = msg.data.lower()
        data_to_send = "0" # กำหนดค่าเริ่มต้นคือ "0" (ปิดไฟทั้งหมด)
        
        # 4. กำหนดเงื่อนไขการส่งข้อมูลตามคำสั่งภาษาไทยและอังกฤษ
        # ตรวจสอบ "แดง" หรือ "red" -> ส่ง 1
        if incoming_data == "red" or incoming_data == "red":
            data_to_send = "1"
        # ตรวจสอบ "เขียว" หรือ "green" -> ส่ง 2
        elif incoming_data == "green" or incoming_data == "green":
            data_to_send = "3"
        # ตรวจสอบ "เหลือง" หรือ "yellow" -> ส่ง 3
        elif incoming_data == "yellow" or incoming_data == "yellow":
            data_to_send = "2"
        # หากเป็นคำสั่งอื่น จะคงค่า data_to_send เป็น "0"
            
        # 5. จัดรูปแบบและส่งข้อมูล
        # เพิ่ม \n (newline) ตามข้อกำหนด และเข้ารหัสเป็น bytes
        message_to_arduino = (data_to_send + '\n').encode('utf-8')
        
        try:
            self.ser.write(message_to_arduino)
            rospy.loginfo(f"Received ROS data: '{msg.data}'. Sent serial command: '{data_to_send}'")
        except serial.SerialException as e:
            rospy.logerr(f"Failed to write to serial port: {e}")
            
    def run(self):
        """
        เริ่มการทำงานของ Node และรอรับข้อความ
        """
        # ทำให้ Node ทำงานอยู่เสมอจนกว่าจะถูกปิด
        rospy.spin()

if __name__ == '__main__':
    node = None
    try:
        node = ArduinoCommunicator()
        node.run()
    except rospy.ROSInterruptException:
        pass
    except Exception as e:
        rospy.logerr(f"An unexpected error occurred: {e}")
    finally:
        # ปิดพอร์ต Serial เมื่อ Node หยุดทำงาน
        if node and node.ser and node.ser.is_open:
            node.ser.close()
            rospy.loginfo("Serial port closed.")
