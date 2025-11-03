"""Modern PII Detector GUI - Complete Working Version"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import json
import re
from config import Config
from model_handler import ModelHandler


class ModernPIIDetectorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{Config.APP_NAME} v{Config.VERSION}")
        self.root.geometry(f"{Config.WINDOW_WIDTH}x{Config.WINDOW_HEIGHT}")
        self.root.minsize(1200, 750)
        
        self.colors = {
            'bg': '#0d1117',
            'card': '#161b22',
            'card_hover': '#1c2128',
            'primary': '#58a6ff',
            'secondary': '#8b5cf6',
            'success': '#3fb950',
            'warning': '#f0883e',
            'danger': '#f85149',
            'text': '#e6edf3',
            'text_dim': '#7d8590',
            'border': '#30363d',
            'scrollbar': '#30363d',
            'scrollbar_active': '#484f58'
        }
        
        self.root.configure(bg=self.colors['bg'])
        self.model_handler = ModelHandler()
        self.last_entities = []
        self.last_text = ""
        self.is_model_loaded = False
        self.use_hybrid = tk.BooleanVar(value=True)
        
        self.presets = {
            "🌐 All PII Types": [
                "person", "name", "first name", "last name", "full name",
                "email", "email address", "phone", "phone number", "mobile number",
                "address", "street address", "city", "state", "country",
                "postal code", "zip code", "location",
                "ssn", "social security number", "passport", "passport number",
                "driver license", "license number", "national id", "tax id",
                "credit card", "credit card number", "bank account", "account number",
                "routing number", "iban", "swift code", "debit card",
                "medical record number", "patient id", "health insurance id",
                "diagnosis", "prescription", "medication", "blood type",
                "employee id", "staff number", "job title", "organization", "company",
                "date of birth", "birthday", "age",
                "username", "user id", "ip address", "mac address",
                "device id", "account", "login",
                "student id", "school", "university", "grade",
                "aadhaar", "tax file number", "nric", "voter id",
                "vin", "serial number", "cvv"
            ],
            "👤 Personal Info": [
                "person", "name", "first name", "last name", "full name",
                "email", "email address", "phone", "phone number",
                "address", "city", "state", "postal code",
                "date of birth", "birthday", "age"
            ],
            "💰 Financial Data": [
                "credit card", "credit card number", "debit card",
                "bank account", "account number", "routing number",
                "iban", "swift code", "ssn", "social security number", "tax id"
            ],
            "🏥 Medical Records": [
                "medical record number", "patient id", "health insurance id",
                "diagnosis", "prescription", "medication", "blood type"
            ],
            "🆔 Government IDs": [
                "ssn", "social security number", "passport", "driver license",
                "national id", "tax id", "aadhaar", "nric", "voter id"
            ],
            "🌍 Contact & Location": [
                "email", "phone", "address", "city", "state", "country",
                "postal code", "ip address"
            ],
            "🔐 Digital Identifiers": [
                "username", "user id", "ip address", "mac address",
                "device id", "serial number", "vin"
            ]
        }
        
        self.current_preset = "🌐 All PII Types"
        
        self.regex_patterns = {
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b(?:\d{4}[\s\-]?){3}\d{4}\b',
            'phone': r'(?:\+\d{1,3}[\s\-]?)?(?:\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{4}|\d{10})\b',
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
            'ip_address': r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b',
            'mac_address': r'\b(?:[0-9A-Fa-f]{2}[:\-]){5}[0-9A-Fa-f]{2}\b',
            'date': r'\b(?:\d{4}[-/]\d{2}[-/]\d{2}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})\b',
            'postal_code': r'\b\d{5}(?:[-\s]\d{4})?\b',
            'passport': r'\b[A-Z]{1,2}\d{6,9}\b',
            'aadhaar': r'\b\d{4}[\s]?\d{4}[\s]?\d{4}\b',
            'tax_file': r'\b\d{3}[\s]?\d{3}[\s]?\d{3}\b',
            'nric': r'\b[SG]\d{7}[A-Z]\b',
            'routing_number': r'\b\d{9}\b',
            'account_number': r'\b\d{8,17}\b',
            'serial_number': r'\b(?:SN|SERIAL)[-]?[A-Z0-9]{8,12}\b',
            'vehicle_vin': r'\b[A-HJ-NPR-Z0-9]{17}\b',
            'cvv': r'(?:CVV|CVC)[\s]*:[\s]*\d{3,4}\b'
        }
        
        self.setup_scrollbar_style()
        self.setup_ui()
        self.load_model_async()
    
    def setup_scrollbar_style(self):
        style = ttk.Style()
        style.theme_use('default')
        style.configure("Vertical.TScrollbar",
                       background=self.colors['scrollbar'],
                       troughcolor=self.colors['bg'],
                       bordercolor=self.colors['border'],
                       arrowcolor=self.colors['text'],
                       relief='flat')
        style.map("Vertical.TScrollbar",
                 background=[('active', self.colors['scrollbar_active'])])
    
    def setup_ui(self):
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.create_header(main_container)
        
        content_frame = tk.Frame(main_container, bg=self.colors['bg'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=3, minsize=400)
        content_frame.grid_columnconfigure(1, weight=2, minsize=320)
        content_frame.grid_columnconfigure(2, weight=3, minsize=400)
        
        self.create_input_panel(content_frame)
        self.create_control_panel(content_frame)
        self.create_output_panel(content_frame)
        
        self.create_footer(main_container)
    
    def create_header(self, parent):
        header = tk.Frame(parent, bg=self.colors['bg'], height=80)
        header.pack(fill=tk.X, padx=20, pady=(15, 10))
        header.pack_propagate(False)
        
        left_frame = tk.Frame(header, bg=self.colors['bg'])
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        tk.Label(left_frame, text="🛡️", bg=self.colors['bg'], font=('Segoe UI', 32)).pack(side=tk.LEFT, padx=(0, 10))
        
        title_frame = tk.Frame(left_frame, bg=self.colors['bg'])
        title_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        tk.Label(title_frame, text="PII Shield Pro", bg=self.colors['bg'], fg=self.colors['primary'], font=('Segoe UI', 24, 'bold')).pack(anchor=tk.W)
        tk.Label(title_frame, text="GLiNER-Powered PII Detection System", bg=self.colors['bg'], fg=self.colors['text_dim'], font=('Segoe UI', 10)).pack(anchor=tk.W)
        
        status_frame = tk.Frame(header, bg=self.colors['card'], relief=tk.FLAT, bd=0)
        status_frame.pack(side=tk.RIGHT, padx=10)
        
        tk.Label(status_frame, text="Model Status", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 8)).pack(padx=15, pady=(8, 2))
        self.model_status = tk.Label(status_frame, text="⏳ Loading...", bg=self.colors['card'], fg=self.colors['warning'], font=('Segoe UI', 11, 'bold'))
        self.model_status.pack(padx=15, pady=(0, 8))
    
    def create_input_panel(self, parent):
        panel = tk.Frame(parent, bg=self.colors['card'])
        panel.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        
        header = tk.Frame(panel, bg=self.colors['card'], height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="📝 Input Text", bg=self.colors['card'], fg=self.colors['text'], font=('Segoe UI', 13, 'bold')).pack(side=tk.LEFT, padx=15, pady=10)
        self.char_count = tk.Label(header, text="0 chars", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 9))
        self.char_count.pack(side=tk.RIGHT, padx=15)
        
        text_frame = tk.Frame(panel, bg=self.colors['bg'])
        text_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        self.input_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, font=('Consolas', 10), bg=self.colors['bg'], fg=self.colors['text'], insertbackground=self.colors['primary'], borderwidth=0, highlightthickness=1, highlightbackground=self.colors['border'], highlightcolor=self.colors['primary'], selectbackground=self.colors['secondary'], relief=tk.FLAT, padx=12, pady=12)
        self.input_text.pack(fill=tk.BOTH, expand=True)
        
        sample = """Enter text to analyze for PII...

Example:
John Doe (john.doe@company.com)
Phone: +1-555-123-4567
SSN: 123-45-6789
Credit Card: 4532-1234-5678-9010"""
        
        self.input_text.insert(1.0, sample)
        self.input_text.bind('<KeyRelease>', self.update_char_count)
        
        toolbar = tk.Frame(panel, bg=self.colors['card'], height=45)
        toolbar.pack(fill=tk.X, padx=15, pady=(0, 12))
        toolbar.pack_propagate(False)
        
        tk.Button(toolbar, text="📁 Load File", command=self.load_file, bg=self.colors['primary'], fg='white', font=('Segoe UI', 9, 'bold'), borderwidth=0, padx=15, pady=6, cursor='hand2', relief=tk.FLAT).pack(side=tk.LEFT, padx=(0, 8))
        tk.Button(toolbar, text="🗑️ Clear", command=self.clear_input, bg=self.colors['card_hover'], fg=self.colors['text_dim'], font=('Segoe UI', 9), borderwidth=0, padx=15, pady=6, cursor='hand2', relief=tk.FLAT).pack(side=tk.LEFT)
        
        self.update_char_count()
    
    def create_control_panel(self, parent):
        panel = tk.Frame(parent, bg=self.colors['bg'])
        panel.grid(row=0, column=1, sticky='nsew', padx=8)
        
        settings_card = tk.Frame(panel, bg=self.colors['card'])
        settings_card.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        
        tk.Label(settings_card, text="⚙️ Settings", bg=self.colors['card'], fg=self.colors['text'], font=('Segoe UI', 13, 'bold')).pack(padx=15, pady=(15, 10))
        
        scroll_container = tk.Frame(settings_card, bg=self.colors['card'])
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=(0, 10))
        
        canvas = tk.Canvas(scroll_container, bg=self.colors['card'], highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview, style="Vertical.TScrollbar")
        scrollable_frame = tk.Frame(canvas, bg=self.colors['card'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas_frame = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.bind('<Configure>', lambda e: canvas.itemconfig(canvas_frame, width=e.width))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        hybrid_frame = tk.Frame(scrollable_frame, bg=self.colors['card'])
        hybrid_frame.pack(fill=tk.X, padx=10, pady=(5, 12))
        tk.Checkbutton(hybrid_frame, text="🔬 Hybrid Mode (AI + Regex)", variable=self.use_hybrid, bg=self.colors['card'], fg=self.colors['success'], selectcolor=self.colors['card'], activebackground=self.colors['card'], font=('Segoe UI', 9, 'bold'), command=self.on_hybrid_toggle).pack(anchor=tk.W)
        tk.Label(hybrid_frame, text="Combines AI with pattern matching", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 8)).pack(anchor=tk.W, pady=(3, 0))
        
        tk.Frame(scrollable_frame, bg=self.colors['border'], height=1).pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(scrollable_frame, text="Entity Types", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 9, 'bold')).pack(anchor=tk.W, padx=10, pady=(0, 8))
        
        self.preset_var = tk.StringVar(value=self.current_preset)
        for preset in self.presets.keys():
            tk.Radiobutton(scrollable_frame, text=preset, variable=self.preset_var, value=preset, bg=self.colors['card'], fg=self.colors['text'], selectcolor=self.colors['card'], activebackground=self.colors['card'], font=('Segoe UI', 9), command=self.on_preset_change, anchor=tk.W).pack(anchor=tk.W, padx=10, pady=2, fill=tk.X)
        
        tk.Frame(scrollable_frame, bg=self.colors['border'], height=1).pack(fill=tk.X, padx=10, pady=10)
        
        threshold_frame = tk.Frame(scrollable_frame, bg=self.colors['card'])
        threshold_frame.pack(fill=tk.X, padx=10, pady=(0, 15))
        tk.Label(threshold_frame, text="AI Confidence Threshold", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 9, 'bold')).pack(anchor=tk.W, pady=(0, 8))
        
        self.threshold_var = tk.DoubleVar(value=0.3)
        self.threshold_slider = tk.Scale(threshold_frame, from_=0, to=1, orient=tk.HORIZONTAL, variable=self.threshold_var, bg=self.colors['card'], fg=self.colors['text'], highlightthickness=0, troughcolor=self.colors['bg'], activebackground=self.colors['primary'], resolution=0.05, showvalue=0, command=self.update_threshold_display)
        self.threshold_slider.pack(fill=tk.X, pady=(0, 5))
        
        labels = tk.Frame(threshold_frame, bg=self.colors['card'])
        labels.pack(fill=tk.X)
        tk.Label(labels, text="Sensitive", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 8)).pack(side=tk.LEFT)
        self.threshold_display = tk.Label(labels, text="30%", bg=self.colors['card'], fg=self.colors['primary'], font=('Segoe UI', 11, 'bold'))
        self.threshold_display.pack()
        tk.Label(labels, text="Precise", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 8)).pack(side=tk.RIGHT)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        actions_frame = tk.Frame(panel, bg=self.colors['card'])
        actions_frame.pack(fill=tk.X)
        tk.Label(actions_frame, text="🚀 Actions", bg=self.colors['card'], fg=self.colors['text'], font=('Segoe UI', 12, 'bold')).pack(padx=15, pady=(12, 10))
        
        self.btn_detect = tk.Button(actions_frame, text="🔍 DETECT PII", command=self.detect_pii, bg=self.colors['primary'], fg='white', font=('Segoe UI', 10, 'bold'), borderwidth=0, relief=tk.FLAT, padx=15, pady=12, cursor='hand2', state=tk.DISABLED)
        self.btn_detect.pack(fill=tk.X, padx=15, pady=(0, 8))
        
        self.btn_anonymize = tk.Button(actions_frame, text="🔒 ANONYMIZE", command=self.anonymize, bg=self.colors['secondary'], fg='white', font=('Segoe UI', 10, 'bold'), borderwidth=0, relief=tk.FLAT, padx=15, pady=12, cursor='hand2', state=tk.DISABLED)
        self.btn_anonymize.pack(fill=tk.X, padx=15, pady=(0, 8))
        
        self.btn_both = tk.Button(actions_frame, text="⚡ DETECT & ANONYMIZE", command=self.detect_and_anonymize, bg=self.colors['success'], fg='white', font=('Segoe UI', 10, 'bold'), borderwidth=0, relief=tk.FLAT, padx=15, pady=12, cursor='hand2', state=tk.DISABLED)
        self.btn_both.pack(fill=tk.X, padx=15, pady=(0, 15))
    
    def create_output_panel(self, parent):
        panel = tk.Frame(parent, bg=self.colors['card'])
        panel.grid(row=0, column=2, sticky='nsew', padx=(8, 0))
        
        header = tk.Frame(panel, bg=self.colors['card'], height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="📊 Results", bg=self.colors['card'], fg=self.colors['text'], font=('Segoe UI', 13, 'bold')).pack(side=tk.LEFT, padx=15, pady=10)
        self.entity_count = tk.Label(header, text="", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 9))
        self.entity_count.pack(side=tk.RIGHT, padx=15)
        
        text_frame = tk.Frame(panel, bg=self.colors['bg'])
        text_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        self.output_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, font=('Consolas', 9), bg=self.colors['bg'], fg=self.colors['text'], borderwidth=0, highlightthickness=1, highlightbackground=self.colors['border'], highlightcolor=self.colors['primary'], selectbackground=self.colors['secondary'], relief=tk.FLAT, padx=12, pady=12, state=tk.DISABLED)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        self.output_text.tag_config('header', foreground=self.colors['primary'], font=('Consolas', 12, 'bold'))
        self.output_text.tag_config('entity', background=self.colors['secondary'], foreground='white', font=('Consolas', 9, 'bold'))
        self.output_text.tag_config('label', foreground=self.colors['success'], font=('Consolas', 9, 'bold'))
        self.output_text.tag_config('success', foreground=self.colors['success'], font=('Consolas', 10, 'bold'))
        self.output_text.tag_config('info', foreground=self.colors['text_dim'])
        
        toolbar = tk.Frame(panel, bg=self.colors['card'], height=45)
        toolbar.pack(fill=tk.X, padx=15, pady=(0, 12))
        toolbar.pack_propagate(False)
        
        tk.Button(toolbar, text="💾 Export", command=self.export_json, bg=self.colors['primary'], fg='white', font=('Segoe UI', 9, 'bold'), borderwidth=0, padx=12, pady=6, cursor='hand2', relief=tk.FLAT).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(toolbar, text="📋 Copy", command=self.copy_results, bg=self.colors['primary'], fg='white', font=('Segoe UI', 9, 'bold'), borderwidth=0, padx=12, pady=6, cursor='hand2', relief=tk.FLAT).pack(side=tk.LEFT, padx=(0, 6))
        tk.Button(toolbar, text="🗑️ Clear", command=self.clear_output, bg=self.colors['card_hover'], fg=self.colors['text_dim'], font=('Segoe UI', 9), borderwidth=0, padx=12, pady=6, cursor='hand2', relief=tk.FLAT).pack(side=tk.LEFT)
    
    def create_footer(self, parent):
        footer = tk.Frame(parent, bg=self.colors['card'], height=40)
        footer.pack(fill=tk.X, padx=20, pady=(0, 15))
        footer.pack_propagate(False)
        
        self.status_indicator = tk.Label(footer, text="●", bg=self.colors['card'], fg=self.colors['success'], font=('Segoe UI', 14))
        self.status_indicator.pack(side=tk.LEFT, padx=(15, 8))
        
        self.status_text = tk.Label(footer, text="Ready", bg=self.colors['card'], fg=self.colors['text'], font=('Segoe UI', 10))
        self.status_text.pack(side=tk.LEFT)
        
        tk.Label(footer, text=f"v{Config.VERSION} | Hybrid Detection", bg=self.colors['card'], fg=self.colors['text_dim'], font=('Segoe UI', 8)).pack(side=tk.RIGHT, padx=15)
    
    def detect_with_regex(self, text):
        regex_entities = []
        for label, pattern in self.regex_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE if label in ['email'] else 0)
            for match in matches:
                matched_text = match.group()
                if self.is_valid_match(label, matched_text):
                    regex_entities.append({'start': match.start(), 'end': match.end(), 'text': matched_text, 'label': label, 'score': 1.0, 'source': 'regex'})
        return regex_entities
    
    def is_valid_match(self, label, text):
        if label == 'phone':
            digits = re.sub(r'\D', '', text)
            return len(digits) >= 10
        if label == 'date':
            return re.search(r'[-/]', text) is not None
        if label == 'ip_address':
            if '.' in text:
                parts = text.split('.')
                if len(parts) == 4:
                    try:
                        return all(0 <= int(p) <= 255 for p in parts)
                    except:
                        return False
            return ':' in text and len(text) > 15
        if label == 'aadhaar':
            digits = re.sub(r'\D', '', text)
            return len(digits) == 12
        if label == 'tax_file':
            digits = re.sub(r'\D', '', text)
            return len(digits) == 9
        if label == 'nric':
            return re.match(r'^[SG]\d{7}[A-Z]$', text) is not None
        if label == 'routing_number':
            return len(text) == 9 and text.isdigit()
        if label == 'vehicle_vin':
            return len(text) == 17
        return True
    
    def merge_entities(self, ai_entities, regex_entities):
        all_entities = list(regex_entities)
        for ai_entity in ai_entities:
            overlaps = any(not (ai_entity['end'] <= e['start'] or ai_entity['start'] >= e['end']) for e in all_entities)
            if not overlaps:
                ai_entity['source'] = 'ai'
                all_entities.append(ai_entity)
        return sorted(all_entities, key=lambda x: x['start'])
    
    def load_model_async(self):
        def load():
            try:
                self.root.after(0, lambda: self.update_status("Loading GLiNER model...", "info"))
                self.model_handler.load_model(Config.DEFAULT_MODEL)
                self.is_model_loaded = True
                self.root.after(0, self.on_model_ready)
            except Exception as e:
                self.root.after(0, lambda: self.on_model_error(str(e)))
        threading.Thread(target=load, daemon=True).start()
    
    def on_model_ready(self):
        self.model_status.config(text="✅ Ready", foreground=self.colors['success'])
        self.btn_detect.config(state=tk.NORMAL)
        self.btn_anonymize.config(state=tk.NORMAL)
        self.btn_both.config(state=tk.NORMAL)
        self.update_status("Model loaded! Ready to detect PII.", "success")
    
    def on_model_error(self, error):
        self.model_status.config(text="❌ Failed", foreground=self.colors['danger'])
        messagebox.showerror("Model Error", f"Failed to load GLiNER model:\n\n{error}")
        self.update_status("Model loading failed", "error")
    
    def update_status(self, message, status_type="info"):
        self.status_text.config(text=message)
        colors = {"success": self.colors['success'], "error": self.colors['danger'], "warning": self.colors['warning'], "info": self.colors['primary']}
        self.status_indicator.config(foreground=colors.get(status_type, self.colors['text_dim']))
    
    def update_char_count(self, event=None):
        text = self.input_text.get(1.0, tk.END).strip()
        count = len(text)
        words = len(text.split())
        self.char_count.config(text=f"{count} chars • {words} words")
    
    def update_threshold_display(self, value):
        percent = int(float(value) * 100)
        self.threshold_display.config(text=f"{percent}%")
    
    def on_preset_change(self):
        self.current_preset = self.preset_var.get()
        count = len(self.presets[self.current_preset])
        self.update_status(f"Selected: {self.current_preset} ({count} types)", "success")
    
    def on_hybrid_toggle(self):
        mode = "Hybrid (AI + Regex)" if self.use_hybrid.get() else "AI Only"
        self.update_status(f"Mode: {mode}", "success")
    
    def get_selected_labels(self):
        return self.presets.get(self.current_preset, [])
    
    def enable_buttons(self):
        if self.is_model_loaded:
            self.btn_detect.config(state=tk.NORMAL)
            self.btn_anonymize.config(state=tk.NORMAL)
            self.btn_both.config(state=tk.NORMAL)
    
    def disable_buttons(self):
        self.btn_detect.config(state=tk.DISABLED)
        self.btn_anonymize.config(state=tk.DISABLED)
        self.btn_both.config(state=tk.DISABLED)
    
    def detect_pii(self):
        text = self.input_text.get(1.0, tk.END).strip()
        if not text:
            messagebox.showwarning("No Input", "Please enter text to analyze")
            return
        
        def process():
            try:
                self.disable_buttons()
                self.root.after(0, lambda: self.update_status("Detecting PII...", "info"))
                
                labels = self.get_selected_labels()
                threshold = self.threshold_var.get()
                ai_entities = self.model_handler.detect_pii(text, labels, threshold)
                
                if self.use_hybrid.get():
                    regex_entities = self.detect_with_regex(text)
                    entities = self.merge_entities(ai_entities, regex_entities)
                else:
                    entities = ai_entities
                
                self.last_entities = entities
                self.last_text = text
                
                self.root.after(0, lambda: self.display_detection_results(text, entities))
                self.root.after(0, lambda: self.update_status(f"Found {len(entities)} PII entities", "success"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Detection failed:\n{str(e)}"))
                self.root.after(0, lambda: self.update_status("Detection failed", "error"))
            finally:
                self.root.after(0, self.enable_buttons)
        
        threading.Thread(target=process, daemon=True).start()
    
    def anonymize(self):
        text = self.input_text.get(1.0, tk.END).strip()
        if not text:
            messagebox.showwarning("No Input", "Please enter text to anonymize")
            return
        
        def process():
            try:
                self.disable_buttons()
                self.root.after(0, lambda: self.update_status("Anonymizing...", "info"))
                
                labels = self.get_selected_labels()
                threshold = self.threshold_var.get()
                ai_entities = self.model_handler.detect_pii(text, labels, threshold)
                
                if self.use_hybrid.get():
                    regex_entities = self.detect_with_regex(text)
                    entities = self.merge_entities(ai_entities, regex_entities)
                else:
                    entities = ai_entities
                
                anonymized = self.model_handler.anonymize_text(text, entities)
                self.last_entities = entities
                self.last_text = text
                
                self.root.after(0, lambda: self.display_anonymized_results(anonymized, entities))
                self.root.after(0, lambda: self.update_status(f"Anonymized {len(entities)} entities", "success"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Anonymization failed:\n{str(e)}"))
                self.root.after(0, lambda: self.update_status("Anonymization failed", "error"))
            finally:
                self.root.after(0, self.enable_buttons)
        
        threading.Thread(target=process, daemon=True).start()
    
    def detect_and_anonymize(self):
        text = self.input_text.get(1.0, tk.END).strip()
        if not text:
            messagebox.showwarning("No Input", "Please enter text to process")
            return
        
        def process():
            try:
                self.disable_buttons()
                self.root.after(0, lambda: self.update_status("Processing...", "info"))
                
                labels = self.get_selected_labels()
                threshold = self.threshold_var.get()
                ai_entities = self.model_handler.detect_pii(text, labels, threshold)
                
                if self.use_hybrid.get():
                    regex_entities = self.detect_with_regex(text)
                    entities = self.merge_entities(ai_entities, regex_entities)
                else:
                    entities = ai_entities
                
                anonymized = self.model_handler.anonymize_text(text, entities)
                self.last_entities = entities
                self.last_text = text
                
                self.root.after(0, lambda: self.display_combined_results(text, entities, anonymized))
                self.root.after(0, lambda: self.update_status(f"Processed {len(entities)} entities", "success"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Processing failed:\n{str(e)}"))
                self.root.after(0, lambda: self.update_status("Processing failed", "error"))
            finally:
                self.root.after(0, self.enable_buttons)
        
        threading.Thread(target=process, daemon=True).start()
    
    def display_detection_results(self, text, entities):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        
        if not entities:
            self.output_text.insert(tk.END, "\n✅ NO PII DETECTED\n\nThe text appears clean.", 'success')
            self.entity_count.config(text="0 entities")
        else:
            self.output_text.insert(tk.END, "=" * 50 + "\n", 'header')
            self.output_text.insert(tk.END, "PII DETECTION RESULTS\n", 'header')
            self.output_text.insert(tk.END, "=" * 50 + "\n\n", 'header')
            
            by_type = {}
            for entity in entities:
                label = entity['label']
                by_type.setdefault(label, []).append(entity)
            
            for label, items in sorted(by_type.items()):
                self.output_text.insert(tk.END, f"{label.upper()}: ", 'label')
                self.output_text.insert(tk.END, f"({len(items)} found)\n", 'info')
                
                for i, item in enumerate(items[:5], 1):
                    entity_text = text[item['start']:item['end']]
                    self.output_text.insert(tk.END, f"  {i}. ")
                    self.output_text.insert(tk.END, f"{entity_text}", 'entity')
                    source = item.get('source', 'ai')
                    self.output_text.insert(tk.END, f" [{source.upper()}]\n")
                
                if len(items) > 5:
                    self.output_text.insert(tk.END, f"  ... and {len(items) - 5} more\n", 'info')
                self.output_text.insert(tk.END, "\n")
            
            self.entity_count.config(text=f"{len(entities)} entities found")
        
        self.output_text.config(state=tk.DISABLED)
    
    def display_anonymized_results(self, anonymized, entities):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        
        self.output_text.insert(tk.END, "=" * 50 + "\n", 'header')
        self.output_text.insert(tk.END, "ANONYMIZED TEXT\n", 'header')
        self.output_text.insert(tk.END, "=" * 50 + "\n\n", 'header')
        
        self.output_text.insert(tk.END, f"Replaced {len(entities)} PII entities\n\n", 'success')
        self.output_text.insert(tk.END, anonymized)
        
        self.entity_count.config(text=f"{len(entities)} entities anonymized")
        self.output_text.config(state=tk.DISABLED)
    
    def display_combined_results(self, text, entities, anonymized):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        
        if not entities:
            self.output_text.insert(tk.END, "\n✅ NO PII DETECTED\n", 'success')
            self.entity_count.config(text="0 entities")
        else:
            self.output_text.insert(tk.END, "=" * 50 + "\n", 'header')
            self.output_text.insert(tk.END, "DETECTED ENTITIES\n", 'header')
            self.output_text.insert(tk.END, "=" * 50 + "\n\n", 'header')
            
            by_type = {}
            for entity in entities:
                by_type.setdefault(entity['label'], []).append(entity)
            
            for label, items in sorted(by_type.items()):
                self.output_text.insert(tk.END, f"{label.upper()}: ", 'label')
                entity_texts = [text[item['start']:item['end']] for item in items[:3]]
                for i, et in enumerate(entity_texts):
                    self.output_text.insert(tk.END, f"{et}", 'entity')
                    if i < len(entity_texts) - 1:
                        self.output_text.insert(tk.END, ", ")
                if len(items) > 3:
                    self.output_text.insert(tk.END, f" +{len(items)-3} more")
                self.output_text.insert(tk.END, "\n")
            
            self.output_text.insert(tk.END, "\n" + "=" * 50 + "\n", 'header')
            self.output_text.insert(tk.END, "ANONYMIZED TEXT\n", 'header')
            self.output_text.insert(tk.END, "=" * 50 + "\n\n", 'header')
            self.output_text.insert(tk.END, anonymized)
            
            self.entity_count.config(text=f"{len(entities)} entities processed")
        
        self.output_text.config(state=tk.DISABLED)
    
    def clear_input(self):
        self.input_text.delete(1.0, tk.END)
        self.update_char_count()
        self.update_status("Input cleared", "info")
    
    def clear_output(self):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state=tk.DISABLED)
        self.last_entities = []
        self.entity_count.config(text="")
        self.update_status("Output cleared", "info")
    
    def load_file(self):
        filename = filedialog.askopenfilename(title="Select Text File", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.input_text.delete(1.0, tk.END)
                self.input_text.insert(1.0, content)
                self.update_char_count()
                self.update_status(f"Loaded: {filename.split('/')[-1]}", "success")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file:\n{str(e)}")
                self.update_status("Load failed", "error")
    
    def export_json(self):
        if not self.last_entities:
            messagebox.showwarning("No Data", "No results to export. Run detection first.")
            return
        
        filename = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json"), ("All files", "*.*")], title="Save Results")
        if filename:
            try:
                from datetime import datetime
                export_data = {
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "total_entities": len(self.last_entities),
                    "threshold": self.threshold_var.get(),
                    "preset": self.current_preset,
                    "hybrid_mode": self.use_hybrid.get(),
                    "entities": self.last_entities
                }
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo("Success", f"Results exported!\n\n{filename}")
                self.update_status("Exported successfully", "success")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed:\n{str(e)}")
                self.update_status("Export failed", "error")
    
    def copy_results(self):
        results = self.output_text.get(1.0, tk.END).strip()
        if not results:
            messagebox.showwarning("No Results", "No results to copy.")
            return
        
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(results)
            self.update_status("Copied to clipboard", "success")
        except Exception as e:
            messagebox.showerror("Error", f"Copy failed:\n{str(e)}")


def main():
    root = tk.Tk()
    app = ModernPIIDetectorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()