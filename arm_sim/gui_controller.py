#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import tkinter as tk
from threading import Thread

JOINT_NAMES = ["joint1", "joint2", "joint3", "joint4", "joint5", "joint6"]
JOINT_LIMITS = {
    "joint1": (-3.14, 3.14),
    "joint2": (-1.57, 1.57),
    "joint3": (-1.57, 1.57),
    "joint4": (-3.14, 3.14),
    "joint5": (-1.57, 1.57),
    "joint6": (-3.14, 3.14),
}

class ArmGUI(Node):
    def __init__(self):
        super().__init__("arm_gui_controller")
        self.pub = self.create_publisher(JointState, "/joint_states", 10)
        self.timer = self.create_timer(0.05, self.publish)
        self.sliders = {}

    def publish(self):
        if not self.sliders:
            return
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = JOINT_NAMES
        msg.position = [self.sliders[j].get() for j in JOINT_NAMES]
        msg.velocity = [0.0] * 6
        msg.effort   = [0.0] * 6
        self.pub.publish(msg)

    def build_gui(self):
        root = tk.Tk()
        root.title("6-DOF Arm Controller")
        root.configure(bg="#1e1e2e")
        root.resizable(False, False)

        tk.Label(root, text="6-DOF Universal Manipulator",
            font=("Helvetica", 14, "bold"),
            bg="#1e1e2e", fg="#cdd6f4").pack(pady=(15, 2))

        tk.Label(root, text="Control Panel",
            font=("Helvetica", 10),
            bg="#1e1e2e", fg="#6c7086").pack(pady=(0, 10))

        frame = tk.Frame(root, bg="#1e1e2e")
        frame.pack(padx=30, pady=5)

        colors = ["#89b4fa","#fab387","#89b4fa","#fab387","#89b4fa","#fab387"]

        for i, joint in enumerate(JOINT_NAMES):
            lo, hi = JOINT_LIMITS[joint]
            tk.Label(frame, text=f"Joint {i+1}",
                font=("Helvetica", 10, "bold"),
                bg="#1e1e2e", fg=colors[i],
                width=8, anchor="w").grid(row=i, column=0, pady=6, padx=(0,10))
            var = tk.DoubleVar(value=0.0)
            self.sliders[joint] = var
            tk.Scale(frame, variable=var, from_=lo, to=hi,
                resolution=0.01, orient=tk.HORIZONTAL, length=320,
                bg="#313244", fg="#cdd6f4", troughcolor="#181825",
                highlightbackground="#1e1e2e",
                activebackground=colors[i],
                bd=0, sliderlength=20).grid(row=i, column=1, pady=6)
            tk.Label(frame, textvariable=var,
                font=("Courier", 9),
                bg="#1e1e2e", fg="#a6e3a1",
                width=6).grid(row=i, column=2, padx=(10,0))

        btn_frame = tk.Frame(root, bg="#1e1e2e")
        btn_frame.pack(pady=15)

        def reset():
            for v in self.sliders.values():
                v.set(0.0)

        def set_pose(pose):
            poses = {
                "ready": [0.0, -0.785, 0.785, 0.0, 0.785, 0.0],
                "wave":  [0.5, -1.0, 0.8, 0.3, 0.5, 1.0],
                "fold":  [0.0, 1.57, -1.57, 0.0, 0.0, 0.0],
            }
            for j, v in zip(JOINT_NAMES, poses[pose]):
                self.sliders[j].set(v)

        cfg = {"font": ("Helvetica", 10, "bold"), "bd": 0,
               "padx": 15, "pady": 6, "cursor": "hand2"}

        tk.Button(btn_frame, text="Reset", bg="#f38ba8", fg="#1e1e2e",
                  command=reset, **cfg).grid(row=0, column=0, padx=8)
        tk.Button(btn_frame, text="Ready", bg="#a6e3a1", fg="#1e1e2e",
                  command=lambda: set_pose("ready"), **cfg).grid(row=0, column=1, padx=8)
        tk.Button(btn_frame, text="Wave",  bg="#89b4fa", fg="#1e1e2e",
                  command=lambda: set_pose("wave"), **cfg).grid(row=0, column=2, padx=8)
        tk.Button(btn_frame, text="Fold",  bg="#fab387", fg="#1e1e2e",
                  command=lambda: set_pose("fold"), **cfg).grid(row=0, column=3, padx=8)

        root.mainloop()

def main():
    rclpy.init()
    node = ArmGUI()
    Thread(target=rclpy.spin, args=(node,), daemon=True).start()
    node.build_gui()
    rclpy.shutdown()

if __name__ == "__main__":
    main()