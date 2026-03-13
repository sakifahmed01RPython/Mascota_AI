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
        
        self.logo_btn = tk.Button(self.logo_frame, text="Add Logo", command=self.load_logo, 
                                  bg=COLORS['accent'], fg='white', font=FONTS['btn'])
        self.logo_btn.pack()
        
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
                # Remove button cleanly
                self.logo_btn.pack_forget()
            except Exception as e:
                messagebox.showerror("Error", str(e))

class InputForm(tk.LabelFrame):
    def __init__(self, parent, predict_callback):
        super().__init__(parent, text="Formulation Parameters", font=FONTS['h2'], 
                         bg=COLORS['panel'], padx=10, pady=10)
        self.pack(fill=tk.X, padx=10, pady=5)
        
        # Configure grid weights for the frame itself
        self.columnconfigure(tuple(range(9)), weight=1) # 3 items * 3 columns per item
        
        self.vars = {}
        
        # LAYOUT CHANGE: 3 Columns instead of 2
        # Each item takes 3 grid columns: Label (1), Input (2), Range (3)
        items_per_row = 3 
        
        for i, (label, key, min_v, max_v, default) in enumerate(INPUT_FIELDS):
            row = i // items_per_row
            col_start = (i % items_per_row) * 4 # 4 columns per item block (Label, Input, Range, Padding)
            
            # 1. Label
            tk.Label(self, text=label, bg=COLORS['panel'], font=FONTS['body']).grid(
                row=row, column=col_start, sticky='w', padx=5, pady=2
            )
            
            # 2. Input Field Container
            input_container = tk.Frame(self, bg=COLORS['panel'])
            input_container.grid(row=row, column=col_start+1, sticky='ew', padx=5)
            
            var = tk.StringVar(value=str(default))
            self.vars[key] = var
            
            # Entry
            entry = tk.Entry(input_container, textvariable=var, width=8, font=FONTS['body'])
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # 3. Range Label
            tk.Label(input_container, text=f"({min_v}-{max_v})", bg=COLORS['panel'], 
                     fg=COLORS['text_light'], font=FONTS['small']).pack(side=tk.LEFT, padx=5)

        # Action Buttons Frame (Centered)
        # Calculate how many rows we used
        total_rows = (len(INPUT_FIELDS) // items_per_row) + 1
        
        btn_frame = tk.Frame(self, bg=COLORS['panel'])
        btn_frame.grid(row=total_rows, column=0, columnspan=12, pady=15)
        
        tk.Button(btn_frame, text="PREDICT", command=predict_callback, 
                  bg=COLORS['success'], fg='white', font=FONTS['btn'], padx=25, pady=5).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="Sample", command=self.load_sample, 
                  bg=COLORS['accent'], fg='white', font=FONTS['btn'], padx=15, pady=5).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Reset", command=self.reset, 
                  bg=COLORS['danger'], fg='white', font=FONTS['btn'], padx=15, pady=5).pack(side=tk.LEFT, padx=5)

    def get_vars(self):
        return self.vars

    def reset(self):
        for i, (l, k, min_v, max_v, d) in enumerate(INPUT_FIELDS):
            self.vars[k].set(str(d))

    def load_sample(self):
        # Safety check to prevent index errors if config mismatch
        if len(SAMPLE_VALUES) != len(INPUT_FIELDS):
            print("Warning: Sample values count mismatch. Using defaults.")
            self.reset()
            return
            
        for i, (l, k, min_v, max_v, d) in enumerate(INPUT_FIELDS):
            self.vars[k].set(SAMPLE_VALUES[i])
