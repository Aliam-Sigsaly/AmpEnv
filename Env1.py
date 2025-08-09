import tkinter as tk
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Create main window
root = tk.Tk()
root.title("ADSR Envelope Visualizer")
root.geometry("800x600")

# Default ADSR values in milliseconds (as percentages of 1 second)
adsr_defaults = {
    'attack': 250,   # 25% of 1000ms
    'decay': 500,    # 50% of 1000ms
    'sustain': 0.5,  # Sustain level (0-1)
    'release': 250   # 25% of 1000ms
}

# Create control frame
control_frame = tk.LabelFrame(root, text="ADSR Parameters", padx=10, pady=10)
control_frame.pack(padx=10, pady=10, fill=tk.X)

# Create ADSR controls
params = {}
for i, (name, value) in enumerate(adsr_defaults.items()):
    # Add unit to labels for non-sustain parameters
    label_text = f"{name.capitalize()}:" if name == 'sustain' else f"{name.capitalize()} (ms):"
    tk.Label(control_frame, text=label_text).grid(row=0, column=i*2, padx=5)

    if name == 'sustain':
        spinbox = tk.Spinbox(control_frame, from_=0.0, to=1.0, increment=0.1, width=5)
    else:
        # FIX 1: Removed invalid 'format' parameter
        spinbox = tk.Spinbox(control_frame, from_=0, to=5000, increment=10, width=5)

    spinbox.delete(0, tk.END)
    spinbox.insert(0, str(value))
    spinbox.grid(row=0, column=i*2+1, padx=5)

    # FIX 2: Use proper event binding for updates
    spinbox.bind('<KeyRelease>', lambda e: update_plot())
    spinbox.bind('<ButtonRelease-1>', lambda e: update_plot())

    params[name] = spinbox

# Create plot area
fig = Figure(figsize=(8, 4), dpi=100)
plot = fig.add_subplot(111)
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

def generate_adsr_envelope():
    """Generate ADSR envelope curve based on current parameters"""
    # Get current values
    a = float(params['attack'].get()) / 1000.0   # Convert ms to seconds
    d = float(params['decay'].get()) / 1000.0
    s = float(params['sustain'].get())
    r = float(params['release'].get()) / 1000.0

    # Time points for each segment
    total_time = a + d + 0.5 + r  # Add 0.5s sustain time
    time = np.linspace(0, total_time, 1000)

    # Create envelope
    envelope = np.zeros_like(time)

    # Attack phase (linear rise)
    attack_phase = time <= a
    envelope[attack_phase] = time[attack_phase] / a

    # Decay phase (exponential fall to sustain)
    decay_phase = (time > a) & (time <= a + d)
    decay_time = time[decay_phase] - a
    envelope[decay_phase] = 1 - (1 - s) * (1 - np.exp(-5 * decay_time / d))

    # Sustain phase (constant)
    sustain_phase = (time > a + d) & (time <= a + d + 0.5)
    envelope[sustain_phase] = s

    # Release phase (exponential fall to zero)
    release_phase = time > a + d + 0.5
    release_time = time[release_phase] - (a + d + 0.5)
    envelope[release_phase] = s * np.exp(-5 * release_time / r)

    return time, envelope

def update_plot():
    """Update the envelope plot with current parameters"""
    plot.clear()

    # Generate new envelope
    time, envelope = generate_adsr_envelope()

    # Get current values for plot annotations
    a = float(params['attack'].get()) / 1000.0
    d = float(params['decay'].get()) / 1000.0
    s = float(params['sustain'].get())
    # FIX 3: Added missing release time calculation
    r = float(params['release'].get()) / 1000.0

    # Plot envelope
    plot.plot(time, envelope, 'b-', linewidth=2)
    plot.set_title("ADSR Envelope")
    plot.set_xlabel("Time (seconds)")
    plot.set_ylabel("Amplitude")
    plot.grid(True, linestyle='--', alpha=0.7)
    plot.set_ylim(0, 1.1)

    # Add phase markers
    plot.axvline(x=a, color='r', linestyle='--', alpha=0.5)
    plot.axvline(x=a+d, color='g', linestyle='--', alpha=0.5)
    plot.axvline(x=a+d+0.5, color='m', linestyle='--', alpha=0.5)

    # Add labels
    plot.text(a/2, 1.05, "Attack", ha='center')
    plot.text(a + d/2, s + 0.05, "Decay", ha='center')
    plot.text(a + d + 0.25, s + 0.05, "Sustain", ha='center')
    plot.text(a + d + 0.5 + r/2, s/2, "Release", ha='center')

    canvas.draw()

# Initialize plot
update_plot()

# Start GUI
root.mainloop()
