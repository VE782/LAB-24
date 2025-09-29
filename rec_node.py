#!/usr/bin/env python3

import rospy
from std_msgs.msg import String
import speech_recognition as sr
import time
import tkinter as tk
from tkinter import ttk
import threading

# --- 1. ROS Initialization ---
try:
    rospy.init_node("speech_talker_en", anonymous=True)
    pub = rospy.Publisher("/box", String, queue_size=10)
    ros_initialized = True
except rospy.exceptions.ROSException as e:
    print(f"ROS Initialization Error: {e}. Running in non-ROS mode.")
    ros_initialized = False


def recognize_speech_thread(duration, label):
    """
    Function runs in a separate thread to handle blocking I/O (microphone listening).
    """
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    global ros_initialized, pub
    
    # 1. Adjust for ambient noise
    label.config(text="Adjusting for ambient noise...")
    root.update() 
    try:
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
    except Exception as e:
        label.config(text=f"Error adjusting noise: {e}")
        root.after(0, lambda: record_button.config(state=tk.NORMAL))
        return

    # 2. Record audio
    label.config(text=f"Please speak within {duration} seconds...")
    root.update() 
    try:
        with mic as source:
            # Use English language recognition (en-US)
            audio = recognizer.listen(source, timeout=duration)
    except sr.WaitTimeoutError:
        label.config(text="No speech detected within time limit.")
        root.after(0, lambda: record_button.config(state=tk.NORMAL))
        return
    except Exception as e:
        label.config(text=f"Error recording audio: {e}")
        root.after(0, lambda: record_button.config(state=tk.NORMAL))
        return

    # 3. Transcribe and Publish
    text = ""
    try:
        # ⚠️ Change language to English
        text = recognizer.recognize_google(audio, language="us-US")
        
        # Use root.after() to safely update GUI
        root.after(0, lambda: label.config(text=f"You said: {text}"))

        # Publish the text to ROS
        if ros_initialized and not rospy.is_shutdown():
            pub.publish(text)
            print(f"Published to /box: {text}")
            
    except sr.UnknownValueError:
        root.after(0, lambda: label.config(text="Could not understand audio."))
    except sr.RequestError as e:
        root.after(0, lambda: label.config(text=f"Connection error (Google Speech Recognition); {e}"))
    except Exception as e:
        root.after(0, lambda: label.config(text=f"An unknown error occurred: {e}"))
    
    # Re-enable the button
    root.after(0, lambda: record_button.config(state=tk.NORMAL))


def start_recording():
    """
    Function called when the RECORD button is pressed.
    Starts the recognition in a new thread.
    """
    record_button.config(state=tk.DISABLED)
    duration = slider.get()
    
    thread = threading.Thread(
        target=recognize_speech_thread, 
        args=(duration, result_label),
        daemon=True
    )
    thread.start()


# ----------------- GUI Setup -----------------

root = tk.Tk()
root.geometry("300x250")
root.title("Speech Recognition (English & ROS Publisher)")
root.configure(bg="#f0e68c")

slider = tk.Scale(root, from_=1, to=10, resolution=1,
                     orient="horizontal", 
                     label="Recording Duration (seconds)", length=200, bg="#add8e6")
slider.set(5)
slider.pack(pady=10)

record_button = ttk.Button(root, text="RECORD", 
                           command=start_recording)
record_button.pack(pady=5)

result_label = tk.Label(root, text="Press the button to start recording.", 
                        bg="#98fb98",
                        wraplength=280,
                        justify=tk.CENTER)
result_label.pack(pady=10, padx=10, fill=tk.X)

status_text = "ROS: Connected" if ros_initialized else "ROS: Disconnected"
ros_status_label = tk.Label(root, text=status_text, 
                            bg="#ccc", fg="#333")
ros_status_label.pack(pady=(0, 10), padx=10, fill=tk.X)

root.mainloop()
