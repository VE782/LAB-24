#!/usr/bin/env python3
import rospy
from std_msgs.msg import String
import tkinter as tk

class ColorBoxGUI:
    """
    คลาสสำหรับสร้างและจัดการ GUI กล่องสีด้วย Tkinter
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Color Box")
        self.root.geometry("200x200")
        
        # สร้าง Canvas สำหรับวาดสี่เหลี่ยม
        self.canvas = tk.Canvas(root, width=200, height=200)
        self.canvas.pack()
        
        # สร้างสี่เหลี่ยมสีเหลืองตั้งต้น
        self.box = self.canvas.create_rectangle(0, 0, 200, 200, fill="yellow")

    def update_color(self, color):
        """
        อัปเดตสีของกล่องสี่เหลี่ยม
        """
        self.canvas.itemconfig(self.box, fill=color)

class CenterNode:
    """
    คลาสสำหรับ ROS Node ที่รับคำสั่งสีและส่งต่อ
    """
    def __init__(self):
        # 1. เริ่มต้น ROS Node
        rospy.init_node("center", anonymous=True)
        
        # 2. สร้าง GUI Instance (Tkinter root object ต้องถูกสร้างก่อน)
        self.gui = ColorBoxGUI(tk.Tk())
        
        # 3. สร้าง Publisher สำหรับส่งข้อความสีที่ประมวลผลแล้ว
        self.pub = rospy.Publisher("/data", String, queue_size=10)
        
        # 4. สร้าง Subscriber สำหรับรับคำสั่งสี
        rospy.Subscriber("/box", String, self.callback)

    def callback(self, msg):
        """
        เมธอด Callback เมื่อได้รับข้อความจาก Topic /box
        """
        # แปลงข้อความให้เป็นตัวพิมพ์เล็กเพื่อเปรียบเทียบ
        color = msg.data.lower()
        
        # เปลี่ยนสีกล่องตามคำสั่ง
        if color == "green":
            display_color = "green"
        elif color == "red":
            display_color = "red"
        else:
            # สีตั้งต้นหากไม่ใช่ 'green' หรือ 'red'
            display_color = "yellow"
            
        # อัปเดต GUI (ต้องใช้สีที่ Tkinter รู้จัก)
        self.gui.update_color(display_color)
        
        # ส่งค่า 'color' เดิม (ที่ถูกทำให้เป็นตัวพิมพ์เล็กแล้ว) ออกไปยัง Topic /data
        self.pub.publish(color)

    def run(self):
        """
        เริ่มการทำงานของ Tkinter event loop (GUI)
        """
        rospy.loginfo("Center Node is running and waiting for messages on /box")
        self.gui.root.mainloop()

if __name__ == "__main__":
    try:
        node = CenterNode()
        node.run()
    except rospy.ROSInterruptException:
        pass
