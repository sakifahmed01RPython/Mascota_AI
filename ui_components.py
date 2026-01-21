# ui_components.py
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
from config import COLORS, FONTS, INPUT_FIELDS, SAMPLE_VALUES

class Header(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['header'], height=100)
        self.pack_propagate(False)
        self.pack(fill=tk.X)
        
        # Logo Area
        self.logo_frame = tk.Frame(self, bg=COLORS['header'])
        self.logo_frame.pack(side=tk.LEFT, padx=20)
        
        tk.Button(self.logo_frame, text="Add Logo", command=self.load_logo, 
                  bg=COLORS['accent'], fg='white').pack()
        
        # Text Area
        text_frame = tk.Frame(self, bg=COLORS['header'])
        text_frame.pack(side=tk.LEFT, padx=40)
        
        tk.Label(text_frame, text="Pet Food AI Assistant", font=FONTS['h1'], 
                 bg=COLORS['header'], fg='white').pack(anchor='w')
        tk.Label(text_frame, text="Optimize Formulations with AI", font=FONTS['body'], 
                 bg=COLORS['header'], fg=COLORS['header_fg']).pack(anchor='w')

    def load_logo(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg")])
        if path:
            try:
                img = Image.open(path).resize((80,80))
                photo = ImageTk.PhotoImage(img)
                lbl = tk.Label(self.logo_frame, image=photo, bg=COLORS['header'])
                lbl.image = photo
                lbl.pack()
                self.logo_frame.pack_forget()
                self.logo_frame.pack(side=tk.LEFT, padx=20)
            except Exception as e:
                messagebox.showerror("Error", str(e))

class InputForm(tk.LabelFrame):
    def __init__(self, parent, predict_callback):
        super().__init__(parent, text="Parameters", font=FONTS['h2'], 
                         bg=COLORS['panel'], padx=10, pady=10)
        self.pack(fill=tk.X, padx=10, pady=5)
        
        self.vars = {}
        
        # Create Grid
        for i, (label, key, min_v, max_v, default) in enumerate(INPUT_FIELDS):
            row, col = i // 2, (i % 2) * 3
            
            tk.Label(self, text=label, bg=COLORS['panel']).grid(row=row, column=col, sticky='w')
            
            container = tk.Frame(self, bg=COLORS['panel'])
            container.grid(row=row, column=col+1)
            
            var = tk.StringVar(value=str(default))
            self.vars[key] = var
            tk.Entry(container, textvariable=var, width=8).pack(side=tk.LEFT)
            tk.Label(container, text=f"({min_v}-{max_v})", bg=COLORS['panel'], 
                     fg=COLORS['text_light']).pack(side=tk.LEFT)

        # Action Buttons
        btn_frame = tk.Frame(self, bg=COLORS['panel'])
        btn_frame.grid(row=4, column=0, columnspan=4, pady=10)
        
        tk.Button(btn_frame, text="PREDICT", command=predict_callback, 
                  bg=COLORS['success'], fg='white', font=FONTS['btn'], padx=20).pack(side=tk.LEFT)
        
        tk.Button(btn_frame, text="Sample", command=self.load_sample, 
                  bg=COLORS['accent'], fg='white', font=FONTS['btn']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Reset", command=self.reset, 
                  bg=COLORS['danger'], fg='white', font=FONTS['btn']).pack(side=tk.LEFT)

    def get_vars(self):
        return self.vars

    def reset(self):
        for i, (l, k, min_v, max_v, d) in enumerate(INPUT_FIELDS):
            self.vars[k].set(str(d))

    def load_sample(self):
        for i, (l, k, min_v, max_v, d) in enumerate(INPUT_FIELDS):
            self.vars[k].set(SAMPLE_VALUES[i])