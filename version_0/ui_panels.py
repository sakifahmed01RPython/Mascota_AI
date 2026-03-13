# ui_panels.py
import tkinter as tk
from tkinter import ttk
from config import COLORS, FONTS
from logic_utils import get_recommendations
from visualizers import ChartManager

class ResultsPanel(tk.LabelFrame):
    def __init__(self, parent):
        super().__init__(parent, text="Analysis Results", font=FONTS['h2'], 
                         bg=COLORS['panel'], padx=10, pady=10)
        self.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.content = tk.Frame(self, bg=COLORS['panel'])
        self.content.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(self.content, text="Waiting for prediction...", bg=COLORS['panel']).pack(expand=True)

    def update(self, data):
        # Clear existing
        for widget in self.content.winfo_children():
            widget.destroy()
            
        # Scores
        pal = data['palatability']
        grade = data['quality']
        
        # Determine colors
        pal_color = COLORS['success'] if pal >= 4 else COLORS['warning']
        grade_color = COLORS['success'] if grade == 'A' else (COLORS['warning'] if grade == 'B' else COLORS['danger'])
        
        # Display Stats
        f1 = tk.Frame(self.content, bg=COLORS['panel'])
        f1.pack(pady=10)
        tk.Label(f1, text=f"Palatability: {pal:.2f}", font=FONTS['h2'], fg=pal_color, bg=COLORS['panel']).pack(side=tk.LEFT, padx=20)
        tk.Label(f1, text=f"Grade: {grade}", font=FONTS['h2'], fg=grade_color, bg=COLORS['panel']).pack(side=tk.LEFT, padx=20)
        
        # Display Recommendations
        recs = get_recommendations(pal, grade)
        tk.Label(self.content, text="Recommendations:", font=FONTS['body'], bg=COLORS['panel']).pack(anchor='w', padx=10)
        
        for r in recs:
            tk.Label(self.content, text=f"• {r}", bg=COLORS['panel'], wraplength=500).pack(anchor='w', padx=20)

class VisualizationPanel(tk.Frame):
    def __init__(self, parent, model, features):
        super().__init__(parent)
        self.pack(fill=tk.BOTH, expand=True)
        
        # Controls
        ctrl = tk.Frame(self, bg=COLORS['header'])
        ctrl.pack(fill=tk.X)
        
        self.chart_mgr = ChartManager(self)
        
        tk.Button(ctrl, text="Radar", command=lambda: self.draw('radar'), bg=COLORS['accent'], fg='white').pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(ctrl, text="Bar", command=lambda: self.draw('bar'), bg=COLORS['accent'], fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(ctrl, text="Importance", command=lambda: self.draw('importance'), bg=COLORS['accent'], fg='white').pack(side=tk.LEFT, padx=5)
        
        # Placeholder
        self.lbl = tk.Label(self, text="Charts appear here", bg='white')
        self.lbl.pack(expand=True, fill=tk.BOTH)
        
        self.last_data = None
        self.model = model
        self.features = features

    def update_data(self, data):
        self.last_data = data['inputs']
        # Remove placeholder
        self.lbl.pack_forget()
        self.chart_mgr.show_canvas()
        self.draw('radar')

    def draw(self, type_):
        if not self.last_data: return
        if type_ == 'radar':
            self.chart_mgr.draw_radar(self.last_data)
        elif type_ == 'bar':
            self.chart_mgr.draw_bar(self.last_data)
        elif type_ == 'importance':
            self.chart_mgr.draw_importance(self.model, self.features)
