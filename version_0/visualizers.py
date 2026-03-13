# visualizers.py
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from config import COLORS

class ChartManager:
    def __init__(self, master_frame):
        self.master = master_frame
        self.fig = Figure(figsize=(5, 4), dpi=100)
        self.fig.patch.set_facecolor('white')
        self.canvas = FigureCanvasTkAgg(self.fig, master=master_frame)
        self.ax = None

    def show_canvas(self):
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def clear(self):
        self.fig.clear()
        self.ax = self.fig.add_subplot(111)

    def draw_radar(self, data):
        self.clear()
        values = list(data.values())
        labels = [k.replace('_', ' ').title() for k in data.keys()]
        
        N = len(labels)
        angles = [n / float(N) * 2 * np.pi for n in range(N)]
        values += values[:1]
        angles += angles[:1]
        
        self.ax = self.fig.add_subplot(111, projection='polar')
        self.ax.plot(angles, values, 'o-', linewidth=2, color=COLORS['accent'])
        self.ax.fill(angles, values, alpha=0.25, color=COLORS['accent'])
        self.ax.set_xticks(angles[:-1])
        self.ax.set_xticklabels(labels)
        self.ax.set_title("Formulation Radar", pad=20)
        self.canvas.draw()

    def draw_bar(self, data):
        self.clear()
        values = list(data.values())
        labels = [k.replace('_', ' ').title() for k in data.keys()]
        
        self.ax.bar(labels, values, color=COLORS['accent'])
        self.ax.set_xticklabels(labels, rotation=45, ha='right')
        self.ax.set_title("Parameters Comparison")
        self.ax.grid(axis='y', linestyle='--', alpha=0.5)
        self.canvas.draw()

    def draw_importance(self, model, feature_names):
        self.clear()
        importance = model.feature_importances_
        indices = np.argsort(importance)[::-1]
        
        sorted_features = [feature_names[i] for i in indices]
        sorted_imp = importance[indices]
        
        self.ax.barh(range(len(sorted_imp)), sorted_imp, color=COLORS['success'])
        self.ax.set_yticks(range(len(sorted_imp)))
        self.ax.set_yticklabels(sorted_features)
        self.ax.invert_yaxis()
        self.ax.set_title("Feature Importance (Palatability)")
        self.canvas.draw()
