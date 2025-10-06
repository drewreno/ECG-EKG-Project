import tkinter as tk
import os
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from scipy.signal import iirfilter, filtfilt, find_peaks, detrend
from matplotlib.widgets import Slider
# Constants
f1, f2 = 15, 40 # Frequency range to be removed from the signal (Hz)
Q = 40 # Quality factor for the band-stop filter
peak_threshold = 3000 # Minimum value for peaks to be considered
peakdist_seconds = 0.2 # Minimum time in seconds between peaks
xfig = 10
yfig = 6
def read_analog_data(filename):
 data_dict = {}
 try:
 with open(filename, 'r') as file:
 for line in file:
 parts = line.strip().split(',')
 if len(parts) == 2:
 time_stamp = float(parts[0])
 rms_value = int(parts[1])
 data_dict[time_stamp] = rms_value
 except FileNotFoundError:
 print(f"File {filename} not found.")
 except Exception as e:
 print(f"An error occurred: {e}")
 return sorted(data_dict.items())
def apply_bandstop_filter(data, fs):
 times, values = zip(*data)
 values = np.array(values)
 nyq = fs / 2
 low = f1 / nyq
 high = f2 / nyq
 b, a = iirfilter(N=4, Wn=[low, high], btype='bandstop', ftype='butter')
 filtered_values = filtfilt(b, a, values)
 return list(zip(times, filtered_values))
def remove_trend(data):
 times, values = zip(*data)
 detrended_values = detrend(values)
 return list(zip(times, detrended_values))
def find_peaks_and_calculate_bpm(data, fs):
 times, values = zip(*data)
 peak_dist_samples = int(fs * peakdist_seconds)
 peaks, _ = find_peaks(values, height=peak_threshold, distance=peak_dist_samples)
 num_peaks = len(peaks)
 duration_in_minutes = (times[-1] - times[0]) / 60
 bpm = num_peaks / duration_in_minutes if duration_in_minutes > 0 else 0
 return bpm, peaks
def plot_ecg(data, peaks, bpm, filename):
 times, values = zip(*data)
 peak_times = [times[p] for p in peaks]
 peak_values = [values[p] for p in peaks]
 fig, ax = plt.subplots(figsize=(xfig, yfig/2))
 plt.subplots_adjust(bottom=0.25)
 ax.plot(times, values, linestyle='-', color='b')
 ax.scatter(peak_times, peak_values, color='red')
 ax.set_title(f'Filtered ECG {filename}')
 ax.set_xlabel('Time (s)')
 ax.set_ylabel('Signal')
 ax.text(0.95, 0.01, f'Average BPM: {bpm:.2f}', verticalalignment='bottom',
horizontalalignment='right', transform=ax.transAxes, color='green', fontsize=12)
 ax.grid(True)

 # Slider
 ax_slider = plt.axes([0.1, 0.1, 0.8, 0.03])
 slider = Slider(ax_slider, 'Time', times[0], times[-1] - 5, valinit=times[0])
 def update(val):
 ax.set_xlim(val, val + 5)
 fig.canvas.draw_idle()
 slider.on_changed(update)
 plt.show()
def plot_rr_intervals(data, peaks, filename):
 times = [data[i][0] for i in peaks]
 rr_intervals = np.diff(times)
 fig, ax = plt.subplots(figsize=(xfig, yfig/2))
 plt.subplots_adjust(bottom=0.25)
 ax.plot(times[:-1], rr_intervals, marker='o', linestyle='-', color='g')
 ax.set_title(f'HRV {filename}')
 ax.set_xlabel('Time (s)')
 ax.set_ylabel('RR Interval (s)')
 ax.grid(True)

 # Slider
 ax_slider = plt.axes([0.1, 0.05, 0.8, 0.03])
 slider = Slider(ax_slider, 'Time', times[0], times[-1] - 5, valinit=times[0])
 def update(val):
 ax.set_xlim(val, val + 5)
 fig.canvas.draw_idle()
 slider.on_changed(update)
 plt.show()
def main():
 root = tk.Tk()
 root.title("File Selector for ECG Analysis")
 root.geometry('300x500')
 plot_choice = tk.StringVar(value="ECG")
 frame = tk.Frame(root)
 frame.pack(fill=tk.BOTH, expand=1)
 scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL)
 lstbox = tk.Listbox(frame, width=50, height=10, yscrollcommand=scrollbar.set)
 scrollbar.config(command=lstbox.yview)
 scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
 lstbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=1)
 try:
 directory = "/home/drewjc/Desktop/Project/RecordingsData"
 file_list = sorted(os.listdir(directory), key=lambda x:
os.path.getctime(os.path.join(directory, x)), reverse=True)
 print("Files found:", file_list)
 except Exception as e:
 print("Error reading directory:", e)
 file_list = []
 for file in file_list:
 if file.endswith('.txt'):
 lstbox.insert(tk.END, file)
 radio_ecg = tk.Radiobutton(root, text="ECG Plot", variable=plot_choice, value="ECG")
 radio_ecg.pack()
 radio_rr = tk.Radiobutton(root, text="RR Interval Plot", variable=plot_choice, value="RR")
 radio_rr.pack()
 btn_load = tk.Button(root, text="Load and Process", command=lambda:
load_and_process())
 btn_load.pack(pady=10)
 btn_exit = tk.Button(root, text="Exit", command=root.destroy)
 btn_exit.pack(pady=10)
 def load_and_process():
 try:
 selected_file = lstbox.get(lstbox.curselection())
 full_path = os.path.join(directory, selected_file)
 data = read_analog_data(full_path)
 if data:
 times, _ = zip(*data)
 fs = 1 / (times[1] - times[0])
 filtered_data = apply_bandstop_filter(data, fs)
 detrended_data = remove_trend(filtered_data)
 bpm, peaks = find_peaks_and_calculate_bpm(detrended_data, fs)
 if plot_choice.get() == "ECG":
 plot_ecg(detrended_data, peaks, bpm, selected_file)
 else:
 plot_rr_intervals(detrended_data, peaks, selected_file)
 except Exception as e:
 print("Error processing file:", e)
 root.mainloop()
if __name__ == "__main__":
 main()