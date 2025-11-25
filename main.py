import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import fitz  # PyMuPDF
import pyttsx3
import pygame
import os
from pydub import AudioSegment
from pydub.utils import which

# ✅ Force Pydub to use correct FFmpeg
AudioSegment.converter = r"C:\ffmpeg\ffmpeg-8.0-essentials_build\bin\ffmpeg.exe"

# If needed, uncomment and specify manually:
# AudioSegment.converter = r"C:\ffmpeg\ffmpeg-8.0-essentials_build\bin\ffmpeg.exe"

# ------------------------------
# FUNCTION: Extract text from PDF
# ------------------------------
def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        pdf = fitz.open(pdf_path)
        for page_num in range(len(pdf)):
            text += pdf[page_num].get_text("text")
        pdf.close()
    except Exception as e:
        raise Exception(f"Failed to read PDF: {e}")
    return text.strip()

# ------------------------------
# FUNCTION: Convert text to audio
# ------------------------------
def convert_to_audio():
    pdf_path = file_path.get().strip()


    # ✅ Validate file path
    if not pdf_path or not os.path.exists(pdf_path):
        messagebox.showerror("Error", "Please select a valid PDF file!")
        return

    text = extract_text_from_pdf(pdf_path)
    if not text:
        messagebox.showwarning("Warning", "No text found in the selected PDF.")
        return

    try:
        os.makedirs("output", exist_ok=True)
        wav_output = "output/temp_audio.wav"
        mp3_output = "output/temp_audio.mp3"

        # Initialize engine
        engine = pyttsx3.init()

        # ✅ Set natural human speed
        base_rate = 175
        user_adjustment = speed_slider.get() - 175
        rate_value = base_rate + user_adjustment
        rate_value = max(150, min(rate_value, 200))

        # ✅ Set volume
        volume_value = volume_slider.get()
        engine.setProperty("rate", rate_value)
        engine.setProperty("volume", volume_value)

        # Optional: voice
        voices = engine.getProperty("voices")
        if len(voices) > 1:
            engine.setProperty("voice", voices[1].id)

        # ✅ Save to temporary WAV
        engine.save_to_file(text, wav_output)
        engine.runAndWait()

        # ✅ Convert WAV → MP3
        sound = AudioSegment.from_wav(wav_output)
        sound.export(mp3_output, format="mp3")

        os.remove(wav_output)  # clean up

        messagebox.showinfo(
            "Conversion Complete ✅",
            f"Audio generated successfully!\n\nSaved as: {mp3_output}\n"
            f"Speed: {rate_value} WPM\nVolume: {volume_value}\n\n🎧 Click 'Play' to listen."
        )

    except Exception as e:
        messagebox.showerror("Error", f"Error converting PDF: {str(e)}")

# ------------------------------
# AUDIO CONTROL FUNCTIONS
# ------------------------------
def play_audio():
    mp3_file = "output/temp_audio.mp3"
    if not os.path.exists(mp3_file):
        messagebox.showwarning("Warning", "No audio found! Please convert a PDF first.")
        return
    try:
        pygame.mixer.init()
        pygame.mixer.music.load(mp3_file)
        pygame.mixer.music.play()
    except Exception as e:
        messagebox.showerror("Error", f"Error playing audio: {str(e)}")

def pause_audio():
    try:
        pygame.mixer.music.pause()
    except:
        pass

def resume_audio():
    try:
        pygame.mixer.music.unpause()
    except:
        pass

def stop_audio():
    try:
        pygame.mixer.music.stop()
    except:
        pass

# ------------------------------
# FUNCTION: Browse PDF
# ------------------------------
def browse_pdf():
    file = filedialog.askopenfilename(
        title="Select a PDF File",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if file:
        file_path.set(file)

# ------------------------------
# GUI SETUP
# ------------------------------
root = tk.Tk()
root.title("PDF to Audiobook Converter")
root.geometry("600x500")
root.config(bg="#f0f0f0")

file_path = tk.StringVar()

# ------------------------------
# GUI ELEMENTS
# ------------------------------
tk.Label(root, text="📘 PDF to Audiobook Converter", font=("Helvetica", 16, "bold"), bg="#f0f0f0").pack(pady=10)

# Read-only entry for file path
entry = tk.Entry(root, textvariable=file_path, width=55, state="readonly")
entry.pack(pady=5)
tk.Button(root, text="📂 Browse PDF", command=browse_pdf, bg="#0078D7", fg="white", width=20).pack(pady=5)

# Speed control
tk.Label(root, text="🕒 Speech Speed:", bg="#f0f0f0", font=("Helvetica", 10, "bold")).pack(pady=5)
speed_slider = tk.Scale(root, from_=100, to=250, orient="horizontal", length=300)
speed_slider.set(175)
speed_slider.pack()

# Volume control
tk.Label(root, text="🔊 Volume:", bg="#f0f0f0", font=("Helvetica", 10, "bold")).pack(pady=5)
volume_slider = tk.Scale(root, from_=0.5, to=1.0, resolution=0.1, orient="horizontal", length=300)
volume_slider.set(1.0)
volume_slider.pack()

# Convert button
tk.Button(root, text="🎧 Convert to Audio", command=lambda: threading.Thread(target=convert_to_audio).start(), bg="purple", fg="white", width=20).pack(pady=15)

# Audio control buttons
controls_frame = tk.Frame(root, bg="#f0f0f0")
controls_frame.pack(pady=10)

tk.Button(controls_frame, text="▶ Play", command=play_audio, bg="green", fg="white", width=10).grid(row=0, column=0, padx=5)
tk.Button(controls_frame, text="⏸ Pause", command=pause_audio, bg="orange", fg="white", width=10).grid(row=0, column=1, padx=5)
tk.Button(controls_frame, text="▶ Resume", command=resume_audio, bg="blue", fg="white", width=10).grid(row=0, column=2, padx=5)
tk.Button(controls_frame, text="⏹ Stop", command=stop_audio, bg="red", fg="white", width=10).grid(row=0, column=3, padx=5)

# Footer
tk.Label(root, text="Developed using Python (Pyttsx3 + Tkinter + Pygame)", bg="#f0f0f0", fg="gray").pack(side="bottom", pady=10)

# ------------------------------
# RUN THE APP
# ------------------------------
root.mainloop()
