import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, Listbox, END, Toplevel
import json
try:
    from hmi_logic import PLCInterface
except ImportError:
    from .hmi_logic import PLCInterface
from PIL import Image, ImageTk
import os
import time
from datetime import datetime

MAX_RECIPES = 50
MAX_STEPS = 100

# File constants
RECIPE_FILE = 'recipes.json'
CONFIG_FILE = 'config.json'
DATALOG_FILE = 'datalog.json'

def load_json(filename):
    """Load JSON file with error handling."""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

# --- MAIN APPLICATION ---
class HMI_App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Ramsons Machine Controller HMI")
        self.geometry("1280x800")
        
        # Modern Dark Theme Styling
        self.style = ttk.Style(self)
        self.style.theme_use('clam')

        # Dark theme colors
        self.bg_color = "#1f2937"  # gray-800
        self.surface_color = "#111827"  # gray-900
        self.accent_color = "#2563eb"  # blue-600
        self.text_color = "#f9fafb"  # gray-50
        self.text_secondary = "#d1d5db"  # gray-300

        # Configure root window
        self.configure(bg=self.surface_color)

        # --- Define modern dark styles ---
        self.style.configure("TFrame", background=self.surface_color)
        self.style.configure("Card.TFrame", background="#374151", relief="flat", borderwidth=1)  # Slightly lighter gray for cards
        self.style.configure("TLabel", background=self.surface_color, foreground=self.text_color, font=('Segoe UI', 11))
        self.style.configure("Header.TLabel", background=self.surface_color, foreground=self.text_color, font=('Segoe UI', 20, 'bold'))
        self.style.configure("Status.TLabel", background="#374151", foreground=self.text_color, font=('Segoe UI', 12, 'bold'))  # Better contrast
        self.style.configure("Title.TLabel", background="#374151", foreground=self.text_color, font=('Segoe UI', 16, 'bold'))  # Better contrast

        # Modern button styles
        self.style.configure("TButton",
                           padding=(12, 8),
                           relief="flat",
                           font=('Segoe UI', 11),
                           borderwidth=0,
                           background=self.bg_color,
                           foreground=self.text_color)
        self.style.map("TButton",
                       background=[('active', '#374151'), ('pressed', '#4b5563'), ('!disabled', self.bg_color)],
                       foreground=[('!disabled', self.text_color)],
                       relief=[('pressed', 'sunken'), ('!pressed', 'flat')])

        # Primary action buttons (green theme)
        self.style.configure("Start.TButton",
                           padding=(16, 12),
                           relief="flat",
                           font=('Segoe UI', 12, 'bold'),
                           borderwidth=0,
                           background="#059669",  # green-600
                           foreground="white")
        self.style.map("Start.TButton",
                       background=[('active', '#047857'), ('pressed', '#065f46'), ('!disabled', '#059669')],
                       foreground=[('!disabled', 'white')])

        # Stop buttons (red theme)
        self.style.configure("Stop.TButton",
                           padding=(16, 12),
                           relief="flat",
                           font=('Segoe UI', 12, 'bold'),
                           borderwidth=0,
                           background="#dc2626",  # red-600
                           foreground="white")
        self.style.map("Stop.TButton",
                       background=[('active', '#b91c1c'), ('pressed', '#991b1b'), ('!disabled', '#dc2626')],
                       foreground=[('!disabled', 'white')])

        # Secondary buttons (blue theme)
        self.style.configure("Secondary.TButton",
                           padding=(12, 8),
                           relief="flat",
                           font=('Segoe UI', 11),
                           borderwidth=0,
                           background="#2563eb",  # blue-600
                           foreground="white")
        self.style.map("Secondary.TButton",
                       background=[('active', '#1d4ed8'), ('pressed', '#1e40af'), ('!disabled', '#2563eb')],
                       foreground=[('!disabled', 'white')])

        # Navigation buttons
        self.style.configure("Nav.TButton",
                           font=('Segoe UI', 14, 'bold'),
                           padding=(16, 24),
                           width=15,
                           relief="flat",
                           borderwidth=0)
        self.style.map("Nav.TButton",
                       background=[('selected', '#2563eb'), ('!selected', '#374151')],
                       foreground=[('selected', 'white'), ('!selected', self.text_color)])

        # Progress bar style
        self.style.configure("TProgressbar",
                           background="#2563eb",
                           troughcolor="#374151",
                           borderwidth=0,
                           lightcolor="#2563eb",
                           darkcolor="#2563eb")
        self.style.map("Nav.TButton",
                       background=[('selected', self.accent_color), ('!selected', self.bg_color), ('active', '#374151')],
                       foreground=[('selected', 'white'), ('!selected', self.text_color)],
                       relief=[('pressed', 'flat'), ('!pressed', 'flat')])

        # Manual control buttons
        self.style.configure("Manual.TButton",
                           padding=(20, 16),
                           relief="flat",
                           font=('Segoe UI', 12, 'bold'),
                           borderwidth=0,
                           background=self.bg_color,
                           foreground=self.text_color)
        self.style.map("Manual.TButton",
                       background=[('active', '#374151'), ('pressed', '#4b5563'), ('!disabled', self.bg_color)],
                       foreground=[('!disabled', self.text_color)])

        # Input fields
        self.style.configure("TEntry",
                           padding=8,
                           relief="flat",
                           font=('Segoe UI', 11),
                           borderwidth=1,
                           fieldbackground="#374151",
                           insertcolor=self.text_color,
                           foreground=self.text_color)
        self.style.configure("TCombobox",
                           padding=8,
                           relief="flat",
                           font=('Segoe UI', 11),
                           borderwidth=1,
                           fieldbackground="#374151",
                           foreground=self.text_color)

        # Progress bars
        self.style.configure("TProgressbar",
                           troughcolor="#374151",
                           background=self.accent_color,
                           lightcolor=self.accent_color,
                           darkcolor=self.accent_color,
                           borderwidth=0)

        # Status indicators
        self.style.configure("Connected.TLabel", background=self.surface_color, foreground="#10b981", font=('Segoe UI', 12, 'bold'))  # green-500
        self.style.configure("Disconnected.TLabel", background=self.surface_color, foreground="#ef4444", font=('Segoe UI', 12, 'bold'))  # red-500

        self.style.configure("Manual.TButton", font=('Helvetica', 12, 'bold'), padding=15)
        self.style.map("Manual.TButton",
                       background=[('active', '#d0e0ff'), ('!disabled', '#ffffff')],
                       foreground=[('!disabled', '#004a9e')])
        
        # Green button style for active/on buttons
        self.style.configure("Manual.Green.TButton", font=('Helvetica', 12, 'bold'), padding=15)
        self.style.map("Manual.Green.TButton",
                       background=[('active', '#80ff80'), ('!disabled', '#00b050')],
                       foreground=[('!disabled', '#000000')])
                       
        self.style.configure("Stop.TButton", font=('Helvetica', 12, 'bold'))
        self.style.map("Stop.TButton",
                       background=[('active', '#ffb0b0'), ('!disabled', '#ff8080')],
                       foreground=[('!disabled', 'white')],
                       bordercolor=[('!disabled', '#c00000')])
                       
        self.style.configure("Start.TButton", font=('Helvetica', 12, 'bold'))
        self.style.map("Start.TButton",
                       background=[('active', '#b0ffb0'), ('!disabled', '#80ff80')],
                       foreground=[('!disabled', 'black')],
                       bordercolor=[('!disabled', '#00c000')])

        self.style.configure("TCombobox", padding=5, font=('Helvetica', 11))
        self.style.configure("TEntry", padding=5, font=('Helvetica', 11))
        self.style.configure("TListbox", font=('Helvetica', 11))
        
        # Recipe Combobox - Bold and Larger
        self.style.configure("Recipe.TCombobox", 
                           padding=8, 
                           font=('Segoe UI', 13, 'bold'),
                           fieldbackground="#374151",
                           foreground=self.text_color)

        # Door Light Button Style
        self.style.configure("DoorLight.TButton",
                           padding=(10, 5),
                           font=('Segoe UI', 10, 'bold'),
                           background="#374151",
                           foreground=self.text_color)
        self.style.map("DoorLight.TButton",
                       background=[('active', '#4b5563'), ('pressed', '#1f2937'), ('!disabled', '#374151')],
                       foreground=[('!disabled', self.text_color)])
        
        self.style.configure("DoorLight.On.TButton",
                           padding=(10, 5),
                           font=('Segoe UI', 10, 'bold'),
                           background="#10b981",
                           foreground="white")
        self.style.map("DoorLight.On.TButton",
                       background=[('active', '#059669'), ('pressed', '#047857'), ('!disabled', '#10b981')],
                       foreground=[('!disabled', 'white')])

        # --- Load Data ---
        self.logic = PLCInterface(status_callback=self.update_status)
        self.recipes_data = self.logic.recipes_data
        self.config_data = self.logic.config_data
        self.datalog_data = self.logic.datalog_data

        self.send_command = self.logic.send_command

        # No ESP, so empty status
        self.current_status = {}
        self.current_page = None
        self.cycle_end_shown = False  # Flag to prevent multiple cycle end popups

        self._create_widgets()

        # Ensure window is visible
        self.deiconify()
        self.focus_force()
        self.lift()
        self.attributes('-topmost', True)
        self.after(100, lambda: self.attributes('-topmost', False))

        self.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _create_widgets(self):
        # Configure root window grid
        self.grid_rowconfigure(0, weight=1)  # Main content
        self.grid_columnconfigure(0, weight=0)  # Sidebar
        self.grid_columnconfigure(1, weight=1)  # Main content

        # --- Sidebar Navigation ---
        sidebar_frame = ttk.Frame(self, style="Card.TFrame", padding=(10, 20))
        sidebar_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 10))

        # Add logo at the top of sidebar
        logo_path = os.path.join(os.path.dirname(__file__), 'assets', 'image logo.jpeg')
        if os.path.exists(logo_path):
            try:
                logo_img = Image.open(logo_path)
                # Resize logo to fit nicely in sidebar (width: ~150px)
                logo_img = logo_img.resize((180, 80), Image.Resampling.LANCZOS)
                self.logo_photo = ImageTk.PhotoImage(logo_img)
                logo_label = tk.Label(sidebar_frame, image=self.logo_photo, bg="#374151")
                logo_label.pack(pady=(0, 20))
            except Exception as e:
                print(f"Error loading logo: {e}")
        else:
            print(f"Logo not found at: {logo_path}")

        # Navigation buttons with icons (using text symbols as icons)
        nav_config = [
            ("Auto Mode", "▶️", AutoPage),
            ("Manual", "🎛️", ManualPage),
            ("Recipes", "📝", RecipePage),
            ("Config", "⚙️", CalibrationPage),
            ("Data Log", "📊", DataLogPage),
            ("System", "🔧", SystemPage)
        ]

        self.nav_buttons = {}
        self.frames = {}

        for i, (name, icon, PageClass) in enumerate(nav_config):
            # Create page frame
            page_frame = PageClass(self, self)
            self.frames[name] = page_frame
            page_frame.grid(row=0, column=1, sticky="nsew")
            page_frame.grid_remove()  # Hide initially

            # Create nav button
            btn_frame = ttk.Frame(sidebar_frame, style="Card.TFrame")
            btn_frame.pack(fill=tk.X, pady=5)

            nav_button = ttk.Button(btn_frame, text=f"{icon} {name}",
                                  command=lambda name=name: self.show_frame(name),
                                  style="Nav.TButton")
            nav_button.pack(fill=tk.X, padx=5, pady=5)
            self.nav_buttons[name] = nav_button

        # Show first frame
        self.show_frame("Auto Mode")
        self.frames["Auto Mode"].on_show()
        self.update_status()

    def show_frame(self, page_name):
        """Show the selected page and update navigation button states."""
        # Check password for System tab
        if page_name == "System":
            password = simpledialog.askstring("System Access", "Enter System Password:", show='*')
            if password != "R@4468":
                messagebox.showerror("Access Denied", "Incorrect password. Access denied.")
                return
        
        # Hide all frames
        for frame in self.frames.values():
            frame.grid_remove()

        # Show selected frame
        if page_name in self.frames:
            self.frames[page_name].grid()
            self.current_page = self.frames[page_name]
            
            # Sync with latest status before showing
            if hasattr(self.current_page, 'update_status'):
                self.current_page.update_status(self.current_status)
                
            if hasattr(self.current_page, 'on_show'):
                self.current_page.on_show()

        # Update navigation button states
        for name, button in self.nav_buttons.items():
            if name == page_name:
                button.state(['selected'])
            else:
                button.state(['!selected'])

    def _on_closing(self):
        """Handles application close event."""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            # Save all data
            self.logic.save_all_data()
            self.destroy()

    def update_status(self, status=None):
        """Update the current page with latest status."""
        if status is None:
            status = self.logic.get_status()
        # Ensure UI updates run on the Tk thread.
        self.after(0, self._update_status_ui, status)

    def _update_status_ui(self, status):
        """Apply status updates on the UI thread."""
        self.current_status = status.copy()
        if self.current_page:
            self.current_page.update_status(status)


    def send_command(self, command_dict):
        """Send a command to the PLC."""
        self.logic.send_command(command_dict)




        
        # Refresh log page if it's visible
        if self.frames["Data Log"].winfo_viewable():
            self.frames["Data Log"].on_show()











    def _handle_mock_command(self, command):
        """Handle commands sent to the mock ESP."""
        cmd = command.get('command')
        
        if cmd == 'set_config':
            self.mock_config = command.get('data', {})
            print(f"Mock ESP: Received config: {self.mock_config}")
            
        elif cmd == 'set_mode':
            mode = command.get('mode', 'idle')
            if mode == 'idle':
                self.mock_state['mode'] = 'Idle'
                self.mock_state['recipe_name'] = '--'
                self.mock_state['current_step'] = -1
                self.mock_state['total_steps'] = 0
                self.mock_state['current_recipe'] = None
            elif mode == 'manual':
                self.mock_state['mode'] = 'Manual'
            print(f"Mock ESP: Set mode to {mode}")
            
        elif cmd == 'load_recipe':
            recipe_data = command.get('recipe_data', command.get('recipe', {}))
            recipe_name = recipe_data.get('name', 'Unknown')
            steps = recipe_data.get('steps', [])
            
            self.mock_state['recipe_name'] = recipe_name
            self.mock_state['total_steps'] = len(steps)
            self.mock_state['current_recipe'] = recipe_data
            self.mock_state['current_step'] = -1  # Not started yet
            self.cycle_end_shown = False  # Reset flag when new recipe is loaded
            print(f"Mock ESP: Loaded recipe '{recipe_name}' with {len(steps)} steps")
            
        elif cmd == 'auto_start':
            if self.mock_state['current_recipe'] and self.mock_state['total_steps'] > 0:
                self.mock_state['mode'] = 'Auto Run'
                self.mock_state['current_step'] = 0
                self.mock_state['step_start_time'] = time.time()
                self.mock_state['recipe_start_time'] = time.time()
                self.cycle_end_shown = False  # Reset flag for new recipe run
                print("Mock ESP: Started auto run")
            
        elif cmd == 'auto_pause':
            if self.mock_state['mode'] == 'Auto Run':
                self.mock_state['mode'] = 'Paused'
                print("Mock ESP: Paused auto run")
            
        elif cmd == 'auto_resume':
            if self.mock_state['mode'] == 'Paused':
                self.mock_state['mode'] = 'Auto Run'
                print("Mock ESP: Resumed auto run")
            
        elif cmd == 'auto_stop':
            self.mock_state['mode'] = 'Idle'
            self.mock_state['current_step'] = -1
            self.cycle_end_shown = False  # Reset flag when recipe is stopped
            print("Mock ESP: Stopped auto run")
            
        elif cmd == 'auto_step_skip':
            if self.mock_state['mode'] in ['Auto Run', 'Paused'] and self.mock_state['current_step'] < self.mock_state['total_steps'] - 1:
                self.mock_state['current_step'] += 1
                self.mock_state['step_start_time'] = time.time()
                print(f"Mock ESP: Skipped to step {self.mock_state['current_step'] + 1}")
            
        elif cmd == 'auto_step_back':
            if self.mock_state['mode'] in ['Auto Run', 'Paused'] and self.mock_state['current_step'] > 0:
                self.mock_state['current_step'] -= 1
                self.mock_state['step_start_time'] = time.time()
                print(f"Mock ESP: Went back to step {self.mock_state['current_step'] + 1}")
            
        elif cmd == 'manual_control':
            # Handle manual control commands
            output = command.get('output')
            state = command.get('state', 0)
            if output == 'drain':
                print(f"Mock ESP: Manual drain {'ON' if state else 'OFF'}")
            elif output == 'hot_water':
                print(f"Mock ESP: Manual hot water {'ON' if state else 'OFF'}")
            elif output == 'cold_water':
                print(f"Mock ESP: Manual cold water {'ON' if state else 'OFF'}")
            elif output == 'direct_steam':
                print(f"Mock ESP: Manual direct steam {'ON' if state else 'OFF'}")
            elif output == 'indirect_steam':
                print(f"Mock ESP: Manual indirect steam {'ON' if state else 'OFF'}")
            elif output == 'door_open':
                self.mock_state['door_open'] = bool(state)
                print(f"Mock ESP: Manual door open {'ON' if state else 'OFF'}")
            elif output == 'door_close':
                self.mock_state['door_open'] = not bool(state)
                print(f"Mock ESP: Manual door close {'ON' if state else 'OFF'}")
            elif output == 'tilt_up':
                print(f"Mock ESP: Manual tilt up {'ON' if state else 'OFF'}")
            elif output == 'tilt_down':
                print(f"Mock ESP: Manual tilt down {'ON' if state else 'OFF'}")
            elif output == 'fwd':
                print(f"Mock ESP: Manual forward {'ON' if state else 'OFF'}")
            elif output == 'rev':
                print(f"Mock ESP: Manual reverse {'ON' if state else 'OFF'}")
            elif output == 'alarm':
                print(f"Mock ESP: Manual alarm {'ON' if state else 'OFF'}")
            elif output == 'dosing':
                print(f"Mock ESP: Manual dosing {'ON' if state else 'OFF'}")
                
        elif cmd == 'manual_rpm':
            rpm = command.get('rpm', 0)
            self.mock_state['target_rpm'] = rpm
            print(f"Mock ESP: Set manual RPM to {rpm}")

    def _update_mock_state(self):
        """Update the mock ESP state for simulation."""
        # Simulate temperature changes
        if self.mock_state['mode'] == 'Manual':
            # In manual mode, slowly approach target temp
            temp_diff = self.mock_state['target_temp'] - self.mock_state['temp']
            if abs(temp_diff) > 0.1:
                self.mock_state['temp'] += temp_diff * 0.1  # Gradual change
        elif self.mock_state['mode'] == 'Auto Run' and self.mock_state['current_recipe']:
            # In auto mode, follow recipe temperatures
            current_step = self.mock_state['current_step']
            if current_step >= 0 and current_step < len(self.mock_state['current_recipe']['steps']):
                step = self.mock_state['current_recipe']['steps'][current_step]
                target_temp = step.get('parallel_temp', 25.0)
                self.mock_state['target_temp'] = target_temp
                
                # Set target_rpm
                self.mock_state['target_rpm'] = step.get('parallel_rpm', 0)
                
                # Set target_water_pulses for water steps
                if step.get('type') == 'Water':
                    target_vol = step.get('value', 0)
                    multiplier = self.mock_config.get('water_multiplier', 1.0)
                    self.mock_state['target_water_pulses'] = target_vol * multiplier
                else:
                    self.mock_state['target_water_pulses'] = 0
                
                temp_diff = target_temp - self.mock_state['temp']
                if abs(temp_diff) > 0.1:
                    self.mock_state['temp'] += temp_diff * 0.05  # Slower change in auto mode
        
        # Simulate RPM changes
        rpm_diff = self.mock_state['target_rpm'] - self.mock_state['current_rpm']
        if abs(rpm_diff) > 1:
            self.mock_state['current_rpm'] += rpm_diff * 0.1
        
        # Simulate water level changes (random small fluctuations)
        import random
        self.mock_state['water_pulses'] += random.randint(-2, 2)
        self.mock_state['water_pulses'] = max(0, self.mock_state['water_pulses'])
        
        # Simulate door status (occasionally changes)
        if random.random() < 0.01:  # 1% chance per update
            self.mock_state['door_open'] = not self.mock_state['door_open']
        
        # Simulate VFD faults (rare)
        if random.random() < 0.001:  # 0.1% chance per update
            self.mock_state['vfd_fault'] = not self.mock_state['vfd_fault']
        
        # Handle auto run step progression
        if self.mock_state['mode'] == 'Auto Run' and self.mock_state['current_recipe']:
            current_step = self.mock_state['current_step']
            if current_step >= 0 and current_step < len(self.mock_state['current_recipe']['steps']):
                step = self.mock_state['current_recipe']['steps'][current_step]
                step_type = step.get('type')
                # Cycle End triggers immediately without waiting
                if step_type == 'Cycle End':
                    step_duration = 0  # Immediate trigger
                elif step_type in ['Wash Time', 'Drain', 'Operator Call', 'Chemical Dosing', 'Jet Spray']:
                    step_duration = step.get('value', 10) * 60  # value in minutes
                else:
                    step_duration = step.get('fwd_time', 60) + step.get('rev_time', 0) + step.get('stop_time', 0)
                if step_duration <= 0 and step_type != 'Cycle End':
                    step_duration = 60  # Default 60 seconds if no time specified
                
                # Set targets based on step
                self.mock_state['target_temp'] = step.get('parallel_temp', 25.0)
                self.mock_state['target_rpm'] = step.get('parallel_rpm', 0)
                
                elapsed = time.time() - self.mock_state['step_start_time']
                self.mock_state['step_time_left'] = max(0, step_duration - elapsed)
                
                # Auto-advance to next step when time is up
                if elapsed >= step_duration:
                    # Check if current step is Cycle End
                    if step_type == 'Cycle End':
                        # Show alarm popup for Cycle End (only once)
                        if not self.cycle_end_shown:
                            self.mock_state['mode'] = 'Idle'
                            self.mock_state['current_step'] = -1
                            self.cycle_end_shown = True
                            print("Mock ESP: Cycle End reached - Process Complete")
                            # Schedule the popup on the main thread
                            self.after(0, lambda: messagebox.showinfo("🎉 Process Complete", f"Recipe '{self.mock_state['recipe_name']}' has been completed successfully!\n\nMachine Stopped."))
                    elif current_step < self.mock_state['total_steps'] - 1:
                        self.mock_state['current_step'] += 1
                        self.mock_state['step_start_time'] = time.time()
                        print(f"Mock ESP: Advanced to step {self.mock_state['current_step'] + 1}")
                    else:
                        # Recipe complete
                        self.mock_state['mode'] = 'Idle'
                        self.mock_state['current_step'] = -1
                        print("Mock ESP: Recipe completed")
            
            # Update total elapsed time
            if self.mock_state['recipe_start_time'] > 0:
                self.mock_state['total_time_elapsed'] = time.time() - self.mock_state['recipe_start_time']


# --- ============================= ---
# ---         PAGE FRAMES           ---
# --- ============================= ---

class AutoPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="Card.TFrame")
        self.controller = controller
        self.current_status = {'mode': 'Idle', 'recipe_name': '--', 'current_step': -1, 'total_steps': 0}

        # Configure grid layout for modern responsive design
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Status & Control Section ---
        status_control_frame = ttk.Frame(self, style="Card.TFrame")
        status_control_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        status_control_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Live Status Cards
        self._create_status_cards(status_control_frame)

        # Recipe Control Card
        self._create_recipe_control_card(status_control_frame)

        # Step Control Card
        self._create_step_control_card(status_control_frame)

        # --- Progress & Animation Section ---
        progress_anim_frame = ttk.Frame(self, style="Card.TFrame")
        progress_anim_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(10, 20))
        progress_anim_frame.grid_columnconfigure((0, 1), weight=1)

        # Live Status Card
        self._create_live_status_card(progress_anim_frame)

        # Machine Animation Card
        self._create_animation_card(progress_anim_frame)

    def _create_status_cards(self, parent):
        """Create live status display cards."""
        # Current Status Card
        status_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        status_card.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        ttk.Label(status_card, text="📊 Current Status", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 10))

        self.status_vars = {
            "Mode": tk.StringVar(value="--"),
            "Recipe": tk.StringVar(value="--"),
            "Current Step": tk.StringVar(value="-- / --"),
            "Current Temp": tk.StringVar(value="-- °C"),
            "Target Temp": tk.StringVar(value="-- °C"),
            "Current RPM": tk.StringVar(value="--"),
            "Current Water Vol": tk.StringVar(value="-- L"),
            "Target Water Vol": tk.StringVar(value="-- L")
        }

        status_items = [
            ("Mode", "🎯"),
            ("Recipe", "📋"),
            ("Current Step", "📍"),
            ("Current Temp", "🌡️"),
            ("Target Temp", "🎯"),
            ("Current RPM", "⚙️"),
            ("Current Water Vol", "💧"),
            ("Target Water Vol", "🎯")
        ]

        for i, (label, icon) in enumerate(status_items):
            item_frame = ttk.Frame(status_card, style="Card.TFrame")
            item_frame.pack(fill=tk.X, pady=2)

            ttk.Label(item_frame, text=f"{icon} {label}:", style="Status.TLabel").pack(side=tk.LEFT)
            ttk.Label(item_frame, textvariable=self.status_vars[label], style="Status.TLabel").pack(side=tk.RIGHT)

    def _create_recipe_control_card(self, parent):
        """Create recipe selection and control card."""
        control_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        control_card.grid(row=0, column=1, sticky="ew", padx=10)

        ttk.Label(control_card, text="🎛️ Recipe Control", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 15))

        # Recipe Selection
        recipe_frame = ttk.Frame(control_card, style="Card.TFrame")
        recipe_frame.pack(fill=tk.X, pady=(0, 30))

        ttk.Label(recipe_frame, text="Select Recipe:", style="TLabel").pack(anchor=tk.W, pady=(0, 5))

        self.recipe_names = [r['name'] for r in self.controller.recipes_data['recipes']]
        self.selected_recipe = tk.StringVar()
        self.recipe_menu = ttk.Combobox(recipe_frame, textvariable=self.selected_recipe,
                                        values=self.recipe_names, state="readonly", style="Recipe.TCombobox")
        self.recipe_menu.pack(fill=tk.X)
        self.recipe_menu.bind("<<ComboboxSelected>>", self.on_recipe_select)

        # Control Buttons
        buttons_frame = ttk.Frame(control_card, style="Card.TFrame")
        buttons_frame.pack(fill=tk.X)

        self.start_btn = ttk.Button(buttons_frame, text="▶️ START", command=self.start_recipe, style="Start.TButton")
        self.start_btn.pack(fill=tk.X, pady=(0, 8))

        self.pause_btn = ttk.Button(buttons_frame, text="⏸️ PAUSE", command=self.pause_recipe, style="Secondary.TButton")
        self.pause_btn.pack(fill=tk.X, pady=(0, 8))

        self.stop_btn = ttk.Button(buttons_frame, text="⏹️ STOP", command=self.stop_recipe, style="Stop.TButton")
        self.stop_btn.pack(fill=tk.X)

    def _create_step_control_card(self, parent):
        """Create step navigation and timer card."""
        step_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        step_card.grid(row=0, column=2, sticky="ew", padx=(10, 0))

        ttk.Label(step_card, text="🎬 Step Control", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 15))

        # Step Navigation
        nav_frame = ttk.Frame(step_card, style="Card.TFrame")
        nav_frame.pack(fill=tk.X, pady=(0, 15))

        self.step_back_btn = ttk.Button(nav_frame, text="⬅️ BACK", command=self.step_back, style="TButton")
        self.step_back_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        self.step_skip_btn = ttk.Button(nav_frame, text="SKIP ➡️", command=self.step_skip, style="TButton")
        self.step_skip_btn.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))

        # Big Timer Display
        timer_frame = ttk.Frame(step_card, style="Card.TFrame", padding=10)
        timer_frame.pack(fill=tk.X)

        # Step Timer
        ttk.Label(timer_frame, text="Step Time Left", style="TLabel").pack(anchor=tk.W)
        self.big_step_timer_var = tk.StringVar(value="--:--")
        ttk.Label(timer_frame, textvariable=self.big_step_timer_var,
                 style="Header.TLabel", foreground="#2563eb").pack(anchor=tk.W)

        # Total Timer
        ttk.Label(timer_frame, text="Total Time Elapsed", style="TLabel").pack(anchor=tk.W, pady=(10, 0))
        self.big_total_timer_var = tk.StringVar(value="--:--")
        ttk.Label(timer_frame, textvariable=self.big_total_timer_var,
                 style="Header.TLabel", foreground="#374151").pack(anchor=tk.W)

        # Edit Current Step Button
        edit_frame = ttk.Frame(step_card, style="Card.TFrame")
        edit_frame.pack(fill=tk.X, pady=(15, 0))

        self.edit_step_btn = ttk.Button(edit_frame, text="✏️ EDIT CURRENT STEP", command=self.edit_current_step_value, style="Secondary.TButton")
        self.edit_step_btn.pack(fill=tk.X)

        # Disable controls on startup
        self.disable_controls()

    def _create_live_status_card(self, parent):
        """Create live status display card."""
        status_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        status_card.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        ttk.Label(status_card, text="📊 Live Status", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 12))

        self.live_status_vars = {
            "Temp": tk.StringVar(value="25.0 °C"),
            "Water Lvl": tk.StringVar(value="0.0 L"),
            "Door": tk.StringVar(value="Closed"),
            "Home": tk.StringVar(value="Yes"),
            "VFD Fault": tk.StringVar(value="No")
        }

        status_items = [
            ("Temp", "🌡️"),
            ("Water Lvl", "💧"),
            ("Door", "🚪"),
            ("Home", "🏠"),
            ("VFD Fault", "⚠️")
        ]

        for label, icon in status_items:
            item_frame = ttk.Frame(status_card, style="Card.TFrame")
            item_frame.pack(fill=tk.X, pady=2)

            ttk.Label(item_frame, text=f"{icon} {label}:", style="Status.TLabel").pack(side=tk.LEFT)
            ttk.Label(item_frame, textvariable=self.live_status_vars[label], style="Status.TLabel").pack(side=tk.RIGHT)
        
        # Door Light control
        door_light_frame = ttk.Frame(status_card, style="Card.TFrame")
        door_light_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(door_light_frame, text="💡 Door Light:", style="Status.TLabel").pack(side=tk.LEFT)
        
        # Square button with slightly rounded edges (ttk.Button default in clam)
        self.door_light_btn = ttk.Button(door_light_frame, text="LIGHT OFF", command=self.toggle_door_light,
                                        style="DoorLight.TButton", width=12)
        self.door_light_btn.pack(side=tk.RIGHT)
        self.door_light_state = False

    def _create_animation_card(self, parent):
        """Create machine animation card."""
        anim_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        anim_card.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        ttk.Label(anim_card, text="⚙️ Machine Status", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 15))

        # Status indicator with color
        indicator_frame = ttk.Frame(anim_card, style="Card.TFrame")
        indicator_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Color indicator circle
        self.status_indicator = tk.Canvas(indicator_frame, width=20, height=20, bg="#374151", highlightthickness=0)
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 10))
        self.status_indicator_circle = self.status_indicator.create_oval(2, 2, 18, 18, fill="#6b7280", outline="#374151", width=2)
        
        # Status text label
        self.status_label_var = tk.StringVar(value="IDLE")
        ttk.Label(indicator_frame, textvariable=self.status_label_var, font=('Segoe UI', 11, 'bold')).pack(side=tk.LEFT)

        # Load and display machine logo
        try:
            logo_path = os.path.join('assets', 'machine.jpeg')
            logo_img = Image.open(logo_path)
            # Resize logo to fit nicely (max 200x150)
            logo_img.thumbnail((200, 150), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(logo_img)
            logo_label = ttk.Label(anim_card, image=self.logo_photo)
            logo_label.pack(pady=(0, 10))
        except Exception as e:
            print(f"Error loading machine logo: {e}")
            # Fallback: use canvas animation if logo fails
            self.anim_canvas = tk.Canvas(anim_card, width=200, height=150, bg=self.controller.bg_color, highlightthickness=0)
            self.anim_canvas.pack()
            self._draw_machine_animation()

        # Status text
        self.machine_status_var = tk.StringVar(value="Mode: --\nRecipe: --")
        status_display = ttk.Label(anim_card, textvariable=self.machine_status_var, style="Status.TLabel", foreground="#f9fafb")
        status_display.pack(anchor=tk.W, pady=(10, 0))

    def _draw_machine_animation(self):
        """Draw the machine animation on canvas."""
        # Drum representation
        self.anim_canvas.create_oval(50, 30, 150, 120, fill="#374151", outline="#4b5563", width=2)

        # Laundry inside (initially hidden)
        self.laundry_item = self.anim_canvas.create_oval(75, 50, 125, 100, fill="#60a5fa", outline="#3b82f6", state='hidden')

        # Water level indicator
        self.water_level = self.anim_canvas.create_rectangle(50, 100, 150, 120, fill="#3b82f6", outline="#2563eb", state='hidden')

        # Status text
        self.status_text = self.anim_canvas.create_text(100, 135, text="IDLE", fill=self.controller.text_color,
                                                       font=('Segoe UI', 10, 'bold'))

    def update_machine_animation(self, mode, has_laundry=False, water_level=0):
        """Update the machine animation based on current state."""
        # Update status indicator color based on mode
        if mode == "Auto Run":
            indicator_color = "#10b981"  # Green for running
            status_text = "RUNNING"
        elif mode == "Paused":
            indicator_color = "#f59e0b"  # Yellow for paused
            status_text = "PAUSED"
        elif mode == "Fault":
            indicator_color = "#ef4444"  # Red for fault
            status_text = "FAULT"
        else:
            indicator_color = "#6b7280"  # Gray for idle
            status_text = "IDLE"
        
        # Update the status indicator
        try:
            self.status_indicator.itemconfig(self.status_indicator_circle, fill=indicator_color)
            self.status_label_var.set(status_text)
        except:
            pass  # Label may not exist in fallback mode
        
        # Keep existing animation logic for canvas if it exists
        if hasattr(self, 'anim_canvas'):
            if mode == "Auto Run":
                self.anim_canvas.itemconfig(self.status_text, text="RUNNING", fill="#10b981")
            elif mode == "Paused":
                self.anim_canvas.itemconfig(self.status_text, text="PAUSED", fill="#f59e0b")
            else:
                self.anim_canvas.itemconfig(self.status_text, text="IDLE", fill=self.controller.text_secondary)

            # Show/hide laundry
            if has_laundry:
                self.anim_canvas.itemconfig(self.laundry_item, state='normal')
            else:
                self.anim_canvas.itemconfig(self.laundry_item, state='hidden')

            # Update water level
            if water_level > 0:
                height = int(20 * min(water_level / 100, 1))  # Max 20 pixels high
                self.anim_canvas.coords(self.water_level, 50, 120-height, 150, 120)
                self.anim_canvas.itemconfig(self.water_level, state='normal')
            else:
                self.anim_canvas.itemconfig(self.water_level, state='hidden')

    def on_show(self):
        """Called when page is raised to the top."""
        # Refresh recipe list
        self.recipe_names = [r['name'] for r in self.controller.recipes_data['recipes']]
        self.recipe_menu['values'] = self.recipe_names
        
        # Get latest status directly from controller to avoid stale data
        latest_status = self.controller.current_status
        self.current_status = latest_status.copy()
        
        current_selection = self.selected_recipe.get()
        
        if current_selection not in self.recipe_names:
            if self.recipe_names:
                self.selected_recipe.set(self.recipe_names[0])
            else:
                self.selected_recipe.set("")
        else:
            self.selected_recipe.set(current_selection)

        # Ensure a recipe is loaded
        if self.current_status.get('recipe_name', '--') in ('--', ''):
            self.send_default_recipe()

        # Handle mode transition
        current_mode = self.current_status.get('mode')
        if current_mode == "Manual":
            print("Auto Mode tab clicked. Requesting IDLE state.")
            # Optimistically update local state for immediate button enabling
            self.current_status['mode'] = 'Idle'
            self.update_status(self.current_status)
            self.controller.send_command({"command": "set_mode", "mode": "idle"})
        elif current_mode == "Paused":
            print("Auto Mode tab clicked. Recipe is paused - keeping paused state.")
            self.update_status(self.current_status)


    # --- NEW HELPER FUNCTIONS to disable/enable buttons ---
    def disable_controls(self):
        """Disables all auto-mode controls."""
        print("Disabling controls...")
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="disabled")
        # Keep stop enabled so user can always reset
        self.stop_btn.config(state="normal") 
        self.step_back_btn.config(state="disabled")
        self.step_skip_btn.config(state="disabled")
        self.edit_step_btn.config(state="disabled")
        
        # Keep recipe menu enabled so user can select a new recipe
        self.recipe_menu.config(state="readonly")

    def enable_controls(self):
        """Enables all auto-mode controls."""
        print("Enabling controls...")
        self.start_btn.config(state="normal")
        self.pause_btn.config(state="normal")
        self.stop_btn.config(state="normal")
        self.step_back_btn.config(state="normal")
        self.step_skip_btn.config(state="normal")
        self.edit_step_btn.config(state="normal")
        self.recipe_menu.config(state="readonly")
    # --- END OF HELPER FUNCTIONS ---

    def toggle_door_light(self):
        """Toggle door light on/off."""
        self.door_light_state = not self.door_light_state
        state_text = "LIGHT ON" if self.door_light_state else "LIGHT OFF"
        
        # Update button design
        if self.door_light_state:
            self.door_light_btn.config(text=state_text, style="DoorLight.On.TButton")
        else:
            self.door_light_btn.config(text=state_text, style="DoorLight.TButton")
            
        print(f"Door light turned {state_text}")
        self.controller.send_command({
            "command": "manual_control",
            "output": "door_light",
            "state": 1 if self.door_light_state else 0
        })

    def send_default_recipe(self):
        """Sends the currently selected (or default) recipe to the ESP."""
        try:
            recipe_name = self.selected_recipe.get()
            if not recipe_name and self.recipe_names:
                recipe_name = self.recipe_names[0]
                self.selected_recipe.set(recipe_name)

            if recipe_name:
                recipe_index = self.recipe_names.index(recipe_name)
                self.controller.send_command({
                    "command": "load_recipe", 
                    "recipe_index": recipe_index,
                    "recipe_data": self.controller.recipes_data["recipes"][recipe_index]
                })
                print(f"Sent default/selected recipe '{recipe_name}'.")
        except Exception as e:
            print(f"Error sending default recipe: {e}")


    def on_recipe_select(self, event):
        """Called when user *manually* selects a recipe from the combobox."""
        
        mode = self.current_status.get('mode', 'Idle')
        if mode == "Auto Run" or mode == "Paused":
            print("Cannot change recipe while machine is running.")
            # Revert to the old recipe name
            self.selected_recipe.set(self.current_status.get('recipe_name', '--'))
            return

        recipe_name = self.selected_recipe.get()
        if not recipe_name or recipe_name not in self.recipe_names:
            return
        recipe_index = self.recipe_names.index(recipe_name)
        
        # Reset cycle end flag when loading a new recipe
        self.controller.cycle_end_shown = False
        
        # Send the selected recipe to the ESP
        self.controller.send_command({
            "command": "load_recipe", 
            "recipe_index": recipe_index,
            "recipe_data": self.controller.recipes_data["recipes"][recipe_index]
        })
        print(f"Sent recipe '{recipe_name}' (Index {recipe_index}) to ESP.")

        # Refresh UI immediately with latest status
        self.controller.update_status(self.controller.logic.get_status())

    def start_recipe(self):
        """Start the auto run cycle with the selected recipe."""
        recipe_name = self.selected_recipe.get()
        if not recipe_name:
            messagebox.showwarning("No Recipe", "Please select a recipe to start.")
            return
        
        # Visual feedback: disabled button while processing
        self.start_btn.config(state="disabled")
        self.start_btn.config(text="⏳ STARTING...")
        self.update_idletasks()
        
        print(f"Starting recipe: {recipe_name}")
        
        try:
            # Check current mode FIRST to decide behavior
            current_mode = self.current_status.get('mode', 'Idle')
            
            if current_mode == "Paused":
                # Resume paused recipe - do NOT reload, just resume
                print(f"Resuming paused recipe: {recipe_name}")
                self.controller.send_command({"command": "auto_resume"})
                print("✓ Auto resume command sent")
            else:
                # Start fresh - load recipe and start from beginning
                recipe_index = self.recipe_names.index(recipe_name)
                recipe_data = self.controller.recipes_data["recipes"][recipe_index]
                
                # Reset cycle end flag for new recipe run
                self.controller.cycle_end_shown = False
                
                # Load the recipe
                self.controller.send_command({
                    "command": "load_recipe", 
                    "recipe_index": recipe_index,
                    "recipe_data": recipe_data
                })
                print(f"✓ Load recipe command sent: {recipe_name}")
                
                # Send start command
                self.controller.send_command({"command": "auto_start"})
                print("✓ Auto start command sent")

            # Refresh UI immediately with latest status
            self.controller.update_status(self.controller.logic.get_status())
            
            # Re-enable button after sending commands
            self.start_btn.config(state="normal")
            self.start_btn.config(text="▶️ START")
                
        except ValueError:
            messagebox.showerror("Error", f"Recipe '{recipe_name}' not found in list")
            self.start_btn.config(state="normal")
            self.start_btn.config(text="▶️ START")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start recipe: {e}")
            print(f"Error: {e}")
            self.start_btn.config(state="normal")
            self.start_btn.config(text="▶️ START")


    def pause_recipe(self):
        """Pause the running auto cycle."""
        current_mode = self.current_status.get('mode', 'Idle')
        if current_mode != "Auto Run":
            messagebox.showwarning("Not Running", "Machine is not in Auto Run mode.")
            return
        
        # Visual feedback
        self.pause_btn.config(state="disabled")
        self.pause_btn.config(text="⏳ PAUSING...")
        self.update_idletasks()
        
        self.controller.send_command({"command": "auto_pause"})
        print("✓ Pause command sent")
        
        # Re-enable button
        self.pause_btn.config(state="normal")
        self.pause_btn.config(text="⏸️ PAUSE")

    def stop_recipe(self):
        """Stop and reset the auto cycle."""
        if messagebox.askyesno("Stop", "Are you sure you want to stop and reset the auto cycle?"):
            self.controller.cycle_end_shown = False  # Reset flag when stopping
            self.controller.send_command({"command": "auto_stop"})
            print("✓ Stop command sent")

    def step_skip(self):
        """Sends a command to skip to the next step."""
        self.controller.send_command({"command": "auto_step_skip"})
        print("Sent AUTO_STEP_SKIP")

    def step_back(self):
        """Sends a command to go back to the previous step."""
        self.controller.send_command({"command": "auto_step_back"})
        print("Sent AUTO_STEP_BACK")

    def edit_current_step_value(self):
        """Allows editing the value of the current running step."""
        mode = self.current_status.get('mode', 'Idle')
        if mode not in ['Auto Run', 'Paused']:
            messagebox.showwarning("Not Running", "Machine must be running or paused to edit current step.")
            return

        current_step = self.current_status.get('current_step', -1)
        if current_step < 0:
            messagebox.showwarning("No Step", "No current step to edit.")
            return

        recipe_name = self.current_status.get('recipe_name', '--')
        if recipe_name == '--':
            messagebox.showwarning("No Recipe", "No recipe loaded.")
            return

        # Find the recipe
        recipe_index = None
        for i, r in enumerate(self.controller.recipes_data['recipes']):
            if r['name'] == recipe_name:
                recipe_index = i
                break
        if recipe_index is None:
            messagebox.showwarning("Recipe Not Found", "Current recipe not found in data.")
            return

        recipe = self.controller.recipes_data['recipes'][recipe_index]
        steps = recipe.get('steps', [])
        if current_step >= len(steps):
            messagebox.showwarning("Invalid Step", "Current step index is out of range.")
            return

        step = steps[current_step]
        step_type = step.get('type')
        
        # Cycle End doesn't need editing
        if step_type == 'Cycle End':
            messagebox.showinfo("Cycle End", "Cycle End step doesn't require any value configuration. It triggers an alarm when the process is complete.")
            return
        
        value_label = "Value"
        if step_type == "Water":
            value_label = "Volume (L)"
        elif step_type == "Steam":
            value_label = "Temperature (°C)"
        elif step_type == "RPM":
            value_label = "RPM"
        elif step_type in ["Wash Time", "Drain", "Operator Call", "Chemical Dosing", "Jet Spray"]:
            value_label = "Duration (min)"
        else:
            messagebox.showwarning("Not Editable", f"Step type '{step_type}' value is not editable.")
            return

        current_value = step.get('value', 0)
        new_value = simpledialog.askfloat("Edit Step Value", f"Enter new {value_label}:", initialvalue=current_value)
        if new_value is not None:
            step['value'] = new_value
            # Save the recipe
            self.controller.logic.save_recipes()
            # Send updated recipe to PLC without resetting the run state
            self.controller.send_command({
                "command": "update_current_recipe",
                "recipe_index": recipe_index,
                "recipe_data": recipe,
                "current_step": current_step
            })
            messagebox.showinfo("Updated", f"Step value updated to {new_value}")

    def update_status(self, status):
        """Receives live status JSON from the main app."""
        self.current_status = status.copy()
        
        # Check if cycle end has been reached and show popup
        if self.controller.logic.cycle_end_reached and not self.controller.cycle_end_shown:
            self.controller.cycle_end_shown = True
            recipe_name = status.get('recipe_name', 'Unknown')
            self.after(100, lambda: messagebox.showinfo("🎉 Process Complete", f"Recipe '{recipe_name}' has been completed successfully!\n\nMachine Stopped."))
        
        # Check ESP status to enable/disable buttons
        mode = status.get('mode', 'Idle')
        recipe_name = status.get('recipe_name', '--')
        
        if mode == "Idle" and recipe_name != "--":
            # We are Idle AND a recipe is loaded, safe to enable
            self.enable_controls()
            self.start_btn.config(text="START") # Ensure text is START
        elif mode == "Auto Run":
            # Machine is running, keep controls enabled
            self.enable_controls()
            self.start_btn.config(text="START") # Ensure text is START
        elif mode == "Paused":
            # Machine is paused, keep controls enabled
            self.enable_controls()
            self.start_btn.config(text="RESUME") # Change text to RESUME
        elif (mode == "Idle" and recipe_name == "--") or mode == "Manual":
            # Disable controls, but keep stop and recipe menu active
            self.disable_controls()
            self.start_btn.config(text="START")
        elif mode == "Fault":
            # Keep stop and recipe menu active
            self.disable_controls()
            self.start_btn.config(text="START")

        self.status_vars["Mode"].set(mode)
        self.status_vars["Recipe"].set(recipe_name)
        
        current_step = status.get('current_step', -1)
        total_steps = status.get('total_steps', 0)
        step_name = None
        current_recipe = status.get('current_recipe')
        if current_step >= 0 and isinstance(current_recipe, dict):
            steps = current_recipe.get('steps', [])
            if current_step < len(steps):
                step_name = steps[current_step].get('type')

        if current_step >= 0:
            step_text = f"{current_step + 1} / {total_steps}"
            if step_name:
                step_text = f"{step_text} - {step_name}"
        else:
            step_text = "--"
        self.status_vars["Current Step"].set(step_text)
        
        step_time = int(status.get('step_time_left', 0))
        step_time_str = f"{step_time // 60:02d}:{step_time % 60:02d}"
        self.big_step_timer_var.set(step_time_str) # Update big timer

        total_time = int(status.get('total_time_elapsed', 0))
        total_time_str = f"{total_time // 60:02d}:{total_time % 60:02d}"
        self.big_total_timer_var.set(total_time_str) # Update big timer

        self.status_vars["Current Temp"].set(f"{status.get('temp', 0):.1f} °C")
        self.status_vars["Target Temp"].set(f"{status.get('target_temp', 0):.1f} °C")

        self.status_vars["Current RPM"].set(status.get('current_rpm', 0))

        water_multiplier = self.controller.config_data.get('water_multiplier', 1.0)
        current_water_vol = status.get('water_pulses', 0) / water_multiplier
        target_water_vol = status.get('target_water_pulses', 0) / water_multiplier

        if current_step >= 0 and isinstance(current_recipe, dict):
            steps = current_recipe.get('steps', [])
            if current_step < len(steps):
                step = steps[current_step]
                if step.get('type') == 'Water':
                    target_water_vol = step.get('value', target_water_vol)

        self.status_vars["Current Water Vol"].set(f"{current_water_vol:.1f} L")
        self.status_vars["Target Water Vol"].set(f"{target_water_vol:.1f} L")

        # Update machine animation
        has_laundry = current_step >= 0 and mode in ["Auto Run", "Paused"]
        water_pulses = status.get('water_pulses', 0)
        target_pulses = status.get('target_water_pulses', 0)
        if target_water_vol > 0:
            target_pulses = target_water_vol * water_multiplier
        water_level = (water_pulses / max(target_pulses, 1)) * 100 if target_pulses > 0 else 0
        self.update_machine_animation(mode, has_laundry, water_level)

        # Update machine status text
        self.machine_status_var.set(f"Mode: {mode}\nRecipe: {recipe_name}")

        # Force UI update
        self.update_idletasks()

    def enable_controls(self):
        """Enable all control buttons."""
        self.start_btn.config(state="normal")
        self.pause_btn.config(state="normal")
        self.stop_btn.config(state="normal")
        self.step_back_btn.config(state="normal")
        self.step_skip_btn.config(state="normal")
        self.recipe_menu.config(state="readonly")

    def disable_controls(self):
        """Disable control buttons (except stop)."""
        self.start_btn.config(state="disabled")
        self.pause_btn.config(state="disabled")
        self.step_back_btn.config(state="disabled")
        self.step_skip_btn.config(state="disabled")
        # Keep recipe menu and stop button enabled
        self.recipe_menu.config(state="disabled")


class ManualPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, style="Card.TFrame")
        self.controller = controller
        
        # Dictionary to track button states (on/off)
        self.manual_buttons = {}
        self.button_states = {}

        # Configure grid layout for modern responsive design
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Control Cards Section ---
        controls_frame = ttk.Frame(self, style="Card.TFrame")
        controls_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        controls_frame.grid_columnconfigure((0, 1), weight=1)

        # Machine Body Control Card
        self._create_machine_body_card(controls_frame)

        # Process Control Card
        self._create_process_control_card(controls_frame)

        # --- RPM & Unloading Control Section ---
        rpm_unload_frame = ttk.Frame(self, style="Card.TFrame")
        rpm_unload_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(10, 20))
        rpm_unload_frame.grid_columnconfigure((0, 1), weight=1)

        # RPM Control Card
        self._create_rpm_control_card(rpm_unload_frame)

        # Unloading Control Card
        self._create_unloading_control_card(rpm_unload_frame)

    def _create_machine_body_card(self, parent):
        """Create machine body control card."""
        body_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        body_card.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        ttk.Label(body_card, text="🏗️ Machine Body", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 15))

        # Create button grid
        button_frame = ttk.Frame(body_card, style="Card.TFrame")
        button_frame.pack(fill=tk.X)

        # Door controls
        door_frame = ttk.Frame(button_frame, style="Card.TFrame")
        door_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(door_frame, text="Door:", style="TLabel").pack(side=tk.LEFT, padx=(0, 10))
        self.create_manual_button(door_frame, "Open", "door_open").pack(side=tk.LEFT, padx=(0, 5))
        self.create_manual_button(door_frame, "Close", "door_close").pack(side=tk.LEFT)

        # Tilt controls
        tilt_frame = ttk.Frame(button_frame, style="Card.TFrame")
        tilt_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(tilt_frame, text="Tilt:", style="TLabel").pack(side=tk.LEFT, padx=(0, 10))
        self.create_manual_button(tilt_frame, "Up", "tilt_up").pack(side=tk.LEFT, padx=(0, 5))
        self.create_manual_button(tilt_frame, "Down", "tilt_down").pack(side=tk.LEFT)

        # Rotation controls
        rotation_frame = ttk.Frame(button_frame, style="Card.TFrame")
        rotation_frame.pack(fill=tk.X)

        ttk.Label(rotation_frame, text="Rotation:", style="TLabel").pack(side=tk.LEFT, padx=(0, 10))
        self.create_manual_button(rotation_frame, "Forward", "fwd").pack(side=tk.LEFT, padx=(0, 5))
        self.create_manual_button(rotation_frame, "Reverse", "rev").pack(side=tk.LEFT)

    def _create_process_control_card(self, parent):
        """Create process control card."""
        process_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        process_card.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        ttk.Label(process_card, text="⚙️ Process Control", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 15))

        # Create button grid
        button_frame = ttk.Frame(process_card, style="Card.TFrame")
        button_frame.pack(fill=tk.X)

        # Water controls
        water_frame = ttk.Frame(button_frame, style="Card.TFrame")
        water_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(water_frame, text="Water:", style="TLabel").pack(side=tk.LEFT, padx=(0, 10))
        self.create_manual_button(water_frame, "Hot", "hot_water").pack(side=tk.LEFT, padx=(0, 5))
        self.create_manual_button(water_frame, "Cold", "cold_water").pack(side=tk.LEFT)

        # Steam controls
        steam_frame = ttk.Frame(button_frame, style="Card.TFrame")
        steam_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(steam_frame, text="Steam:", style="TLabel").pack(side=tk.LEFT, padx=(0, 10))
        self.create_manual_button(steam_frame, "Direct", "direct_steam").pack(side=tk.LEFT, padx=(0, 5))
        self.create_manual_button(steam_frame, "Indirect", "indirect_steam").pack(side=tk.LEFT)

        # Other controls
        other_frame = ttk.Frame(button_frame, style="Card.TFrame")
        other_frame.pack(fill=tk.X)

        ttk.Label(other_frame, text="Other:", style="TLabel").pack(side=tk.LEFT, padx=(0, 10))
        self.create_manual_button(other_frame, "Drain", "drain").pack(side=tk.LEFT, padx=(0, 5))
        self.create_manual_button(other_frame, "Alarm", "alarm").pack(side=tk.LEFT, padx=(0, 5))
        self.create_manual_button(other_frame, "Dosing", "dosing").pack(side=tk.LEFT, padx=(0, 5))
        # Manual Light Toggle (Square Rounded Design)
        self.manual_door_light_btn = ttk.Button(other_frame, text="💡 LIGHT OFF", command=self.toggle_manual_door_light, 
                                               style="DoorLight.TButton")
        self.manual_door_light_btn.pack(side=tk.LEFT, padx=(10, 0))
        
        self.manual_door_light_state = False

    def _create_rpm_control_card(self, parent):
        """Create RPM control card."""
        rpm_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        rpm_card.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        ttk.Label(rpm_card, text="🔄 Manual RPM Control", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 15))

        # RPM Control Frame
        control_frame = ttk.Frame(rpm_card, style="Card.TFrame")
        control_frame.pack(fill=tk.X)

        # Slider and value display
        slider_frame = ttk.Frame(control_frame, style="Card.TFrame")
        slider_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(slider_frame, text="RPM Setting:", style="TLabel").pack(anchor=tk.W, pady=(0, 8))

        # Slider container
        slider_container = ttk.Frame(slider_frame, style="Card.TFrame")
        slider_container.pack(fill=tk.X)

        self.rpm_scale_var = tk.DoubleVar()
        self.rpm_scale = ttk.Scale(slider_container, from_=0, to=100, orient=tk.HORIZONTAL,
                                  variable=self.rpm_scale_var, command=self.on_rpm_slide, style="TScale")
        self.rpm_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        self.rpm_label = ttk.Label(slider_container, text="0", style="Header.TLabel", width=4)
        self.rpm_label.pack(side=tk.LEFT)

        # Set RPM Button
        self.rpm_set_btn = ttk.Button(control_frame, text="⚙️ SET RPM", command=self.set_rpm, style="Primary.TButton")
        self.rpm_set_btn.pack(fill=tk.X, pady=(10, 0))

    def create_manual_button(self, parent, text, command_key):
        """Helper to create a toggle-based manual button."""
        btn = ttk.Button(
            parent, 
            text=text, 
            style="Manual.TButton",
            command=lambda k=command_key: self.toggle_manual_button(k)
        )
        
        # Store button reference and initialize state as OFF
        self.manual_buttons[command_key] = btn
        self.button_states[command_key] = False  # False = off (white), True = on (green)
        
        return btn
    
    def toggle_manual_button(self, output_key):
        """Toggle button state and send command."""
        # Toggle the state
        self.button_states[output_key] = not self.button_states[output_key]
        new_state = self.button_states[output_key]
        state_value = 1 if new_state else 0
        
        # Update button appearance
        btn = self.manual_buttons[output_key]
        if new_state:
            # Green color when ON
            btn.configure(style="Manual.Green.TButton")
        else:
            # White/gray color when OFF
            btn.configure(style="Manual.TButton")
        
        print(f"Manual command: {output_key} -> {'ON' if state_value == 1 else 'OFF'}")
        
        # Send command
        self.controller.send_command({
            "command": "manual_control",
            "output": output_key,
            "state": state_value
        })

    def send_manual(self, output_key, state):
        """Send a single manual command (legacy - kept for compatibility)."""
        print(f"Manual command: {output_key} -> {'ON' if state == 1 else 'OFF'}")
        self.controller.send_command({
            "command": "manual_control",
            "output": output_key,
            "state": state
        })

    def on_rpm_slide(self, val_str):
        """Update label as slider moves."""
        val = float(val_str)
        self.rpm_label.config(text=f"{val:.0f}")

    def set_rpm(self):
        """Send the manual RPM setpoint from the slider."""
        rpm = int(self.rpm_scale_var.get())
        print(f"Setting manual RPM to: {rpm}")
        self.controller.send_command({
            "command": "manual_rpm",
            "rpm": rpm
        })

    def toggle_manual_door_light(self):
        """Toggle door light on/off in manual mode."""
        self.manual_door_light_state = not self.manual_door_light_state
        
        # Update button design
        state_text = "💡 LIGHT ON" if self.manual_door_light_state else "💡 LIGHT OFF"
        if self.manual_door_light_state:
            self.manual_door_light_btn.config(text=state_text, style="DoorLight.On.TButton")
        else:
            self.manual_door_light_btn.config(text=state_text, style="DoorLight.TButton")
        
        print(f"Door light turned {state_text}")
        self.controller.send_command({
            "command": "manual_control",
            "output": "door_light",
            "state": 1 if self.manual_door_light_state else 0
        })

    def _create_unloading_control_card(self, parent):
        """Create unloading control card with start/stop button and time inputs."""
        unloading_card = ttk.Frame(parent, style="Card.TFrame", padding=15)
        unloading_card.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        ttk.Label(unloading_card, text="🔄 Manual Unloading Control", style="Title.TLabel").pack(anchor=tk.W, pady=(0, 15))

        # Control Frame
        control_frame = ttk.Frame(unloading_card, style="Card.TFrame")
        control_frame.pack(fill=tk.X)

        # Time inputs frame
        time_input_frame = ttk.Frame(control_frame, style="Card.TFrame")
        time_input_frame.pack(fill=tk.X, pady=(0, 15))

        # Forward Time input
        fwd_time_frame = ttk.Frame(time_input_frame, style="Card.TFrame")
        fwd_time_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(fwd_time_frame, text="Forward Time (seconds):", style="TLabel").pack(anchor=tk.W, pady=(0, 5))

        self.unload_fwd_time_var = tk.StringVar(value="10")
        self.unload_fwd_entry = ttk.Entry(fwd_time_frame, textvariable=self.unload_fwd_time_var, width=10)
        self.unload_fwd_entry.pack(anchor=tk.W)

        # Reverse Time input
        rev_time_frame = ttk.Frame(time_input_frame, style="Card.TFrame")
        rev_time_frame.pack(fill=tk.X)

        ttk.Label(rev_time_frame, text="Reverse Time (seconds):", style="TLabel").pack(anchor=tk.W, pady=(0, 5))

        self.unload_rev_time_var = tk.StringVar(value="10")
        self.unload_rev_entry = ttk.Entry(rev_time_frame, textvariable=self.unload_rev_time_var, width=10)
        self.unload_rev_entry.pack(anchor=tk.W)

        # Unloading Start/Stop Button Frame
        button_frame = ttk.Frame(control_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X)

        self.unload_running = False
        self.unload_start_btn = ttk.Button(button_frame, text="▶️ START UNLOADING", command=self.start_unloading, style="Start.TButton")
        self.unload_start_btn.pack(fill=tk.X, pady=(10, 5))

        self.unload_stop_btn = ttk.Button(button_frame, text="⏹️ STOP UNLOADING", command=self.stop_unloading, style="Stop.TButton", state="disabled")
        self.unload_stop_btn.pack(fill=tk.X)

    def start_unloading(self):
        """Start the manual unloading process."""
        try:
            fwd_time = int(self.unload_fwd_time_var.get())
            rev_time = int(self.unload_rev_time_var.get())
            
            if fwd_time < 0 or rev_time < 0:
                messagebox.showwarning("Invalid Input", "Time values must be non-negative.")
                return
            
            print(f"Starting unloading: Forward {fwd_time}s, Reverse {rev_time}s")
            self.unload_running = True
            self.unload_start_btn.config(state="disabled")
            self.unload_stop_btn.config(state="normal")
            self.unload_fwd_entry.config(state="disabled")
            self.unload_rev_entry.config(state="disabled")
            
            # Send unloading command to controller
            self.controller.send_command({
                "command": "manual_unloading",
                "fwd_time": fwd_time,
                "rev_time": rev_time
            })
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid integer values for time inputs.")

    def stop_unloading(self):
        """Stop the manual unloading process."""
        print("Stopping unloading")
        self.unload_running = False
        self.unload_start_btn.config(state="normal")
        self.unload_stop_btn.config(state="disabled")
        self.unload_fwd_entry.config(state="normal")
        self.unload_rev_entry.config(state="normal")
        
        # Send stop command
        self.controller.send_command({"command": "manual_unloading_stop"})

    def update_status(self, status):
        """Update status and disable/enable buttons based on machine mode."""
        current_mode = status.get('mode', 'Idle')
        recipe_name = status.get('recipe_name', '--')
        
        # Disable manual controls if in Auto Run or Paused mode
        if current_mode in ['Auto Run', 'Paused']:
            self.disable_manual_controls()
        else:
            self.enable_manual_controls()
            
            # SPECIFIC FIX: Manual unloading control must remain inactive 
            # when Auto mode is active (recipe loaded and in progress)
            if recipe_name != '--':
                self.unload_start_btn.config(state="disabled")
                self.unload_fwd_entry.config(state="disabled")
                self.unload_rev_entry.config(state="disabled")
    
    def disable_manual_controls(self):
        """Disable all manual control buttons and reset their state to OFF."""
        # Reset and disable all machine body and process control buttons
        for key, btn in self.manual_buttons.items():
            # Reset state to OFF
            self.button_states[key] = False
            # Set button style to white (OFF)
            btn.configure(style="Manual.TButton")
            # Disable the button
            btn.config(state="disabled")
        
        # Reset and disable door light button in manual
        self.manual_door_light_state = False
        self.manual_door_light_btn.configure(style="Manual.TButton")
        self.manual_door_light_btn.config(state="disabled")
        
        # Disable RPM button and slider
        self.rpm_set_btn.config(state="disabled")
        self.rpm_scale.config(state="disabled")
        
        # Disable unloading buttons and entries
        self.unload_start_btn.config(state="disabled")
        self.unload_stop_btn.config(state="disabled")
        self.unload_fwd_entry.config(state="disabled")
        self.unload_rev_entry.config(state="disabled")
    
    def enable_manual_controls(self):
        """Enable all manual control buttons."""
        # Enable all machine body and process control buttons
        for btn in self.manual_buttons.values():
            btn.config(state="normal")
        
        # Enable door light button
        self.manual_door_light_btn.config(state="normal")
        
        # Enable RPM button and slider
        self.rpm_set_btn.config(state="normal")
        self.rpm_scale.config(state="normal")
        
        # Enable unloading buttons (if not currently running)
        if not self.unload_running:
            self.unload_start_btn.config(state="normal")
            self.unload_stop_btn.config(state="disabled")
        else:
            self.unload_start_btn.config(state="disabled")
            self.unload_stop_btn.config(state="normal")

    def on_show(self):
        """When switching to manual, pause if auto is running, then enter manual mode."""
        # Check if machine is currently in Auto Run mode
        current_status = self.controller.logic.get_status()
        current_mode = current_status.get('mode', 'Idle')
        
        # If in Auto Run, pause the recipe first
        if current_mode == "Auto Run":
            self.controller.send_command({"command": "auto_pause"})
            print("Auto mode paused - switching to manual mode")
        
        # Now set manual mode
        print("Manual Mode tab clicked. Requesting MANUAL state.")
        # Optimistically update local state
        status = self.controller.logic.get_status()
        status['mode'] = 'Manual'
        self.controller.update_status(status)
        self.controller.send_command({"command": "set_mode", "mode": "manual"})
        
        # Reset the RPM slider and send a 0 RPM command
        self.rpm_scale_var.set(0)
        self.rpm_label.config(text="0")
        self.set_rpm()


class RecipePage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.current_recipe_index = 0
        self.current_step_index = -1 # No step selected
        self.step_editor_vars = {}   # Holds tk.StringVars for the editor
        self.current_editor_frame = None # Frame for dynamic step editor

        ttk.Label(self, text="Recipe Editor", style="Header.TLabel").grid(row=0, column=0, pady=10, padx=10, sticky="w")

        main_frame = ttk.Frame(self, padding=10)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        main_frame.grid_columnconfigure(0, weight=1) # Recipe List
        main_frame.grid_columnconfigure(1, weight=1) # Step List
        main_frame.grid_columnconfigure(2, weight=2) # Step Editor
        main_frame.grid_rowconfigure(0, weight=1)

        # --- Column 1: Recipe List ---
        recipe_list_frame = ttk.Frame(main_frame, padding=10, relief="groove", borderwidth=2)
        recipe_list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        recipe_list_frame.grid_rowconfigure(1, weight=1)
        recipe_list_frame.grid_columnconfigure(0, weight=1)
        
        ttk.Label(recipe_list_frame, text=f"Recipes (Total: {MAX_RECIPES})", font=('Helvetica', 12, 'bold')).grid(row=0, column=0, sticky="w", pady=5)
        
        recipe_scrollbar = ttk.Scrollbar(recipe_list_frame, orient=tk.VERTICAL)
        self.recipe_listbox = Listbox(recipe_list_frame, yscrollcommand=recipe_scrollbar.set, height=30, exportselection=False, font=('Helvetica', 11))
        recipe_scrollbar.config(command=self.recipe_listbox.yview)
        
        self.recipe_listbox.grid(row=1, column=0, sticky="nsew")
        recipe_scrollbar.grid(row=1, column=1, sticky="ns")
        
        self.recipe_listbox.bind("<<ListboxSelect>>", self.on_recipe_select)
        
        rename_btn = ttk.Button(recipe_list_frame, text="Rename Selected Recipe", command=self.rename_recipe)
        rename_btn.grid(row=2, column=0, columnspan=2, sticky="ew", pady=5)

        # --- Column 2: Step List ---
        step_list_frame = ttk.Frame(main_frame, padding=10, relief="groove", borderwidth=2)
        step_list_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        step_list_frame.grid_rowconfigure(1, weight=1)
        step_list_frame.grid_columnconfigure(0, weight=1)
        
        self.step_list_label = ttk.Label(step_list_frame, text=f"Steps (Max: {MAX_STEPS})", font=('Helvetica', 12, 'bold'))
        self.step_list_label.grid(row=0, column=0, columnspan=3, sticky="w", pady=5)

        step_scrollbar = ttk.Scrollbar(step_list_frame, orient=tk.VERTICAL)
        self.step_listbox = Listbox(step_list_frame, yscrollcommand=step_scrollbar.set, height=30, width=40, exportselection=False, font=('Helvetica', 11))
        step_scrollbar.config(command=self.step_listbox.yview)
        
        self.step_listbox.grid(row=1, column=0, columnspan=3, sticky="nsew")
        step_scrollbar.grid(row=1, column=3, sticky="ns")
        
        self.step_listbox.bind("<<ListboxSelect>>", self.on_step_select)
        
        # Step control buttons
        btn_frame = ttk.Frame(step_list_frame)
        btn_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=5)
        btn_frame.grid_columnconfigure((0,1,2), weight=1)
        
        ttk.Button(btn_frame, text="Move Up", command=lambda: self.move_step(-1)).grid(row=0, column=0, sticky="ew", padx=2)
        ttk.Button(btn_frame, text="Move Down", command=lambda: self.move_step(1)).grid(row=0, column=1, sticky="ew", padx=2)
        ttk.Button(btn_frame, text="Delete", command=self.delete_step, style="Stop.TButton").grid(row=0, column=2, sticky="ew", padx=2)

        # --- Column 3: Step Editor ---
        self.editor_frame = ttk.Frame(main_frame, padding=10, relief="groove", borderwidth=2)
        self.editor_frame.grid(row=0, column=2, sticky="nsew")
        self.editor_frame.grid_rowconfigure(2, weight=1) # Dynamic area
        self.editor_frame.grid_columnconfigure(0, weight=1)
        
        ttk.Label(self.editor_frame, text="Step Editor", font=('Helvetica', 14, 'bold')).grid(row=0, column=0, sticky="w", pady=5)
        
        # Add Step Type
        add_step_frame = ttk.Frame(self.editor_frame, padding=5)
        add_step_frame.grid(row=1, column=0, sticky="ew", pady=10)
        ttk.Label(add_step_frame, text="Add New Step:").pack(side=tk.LEFT)
        
        self.new_step_type = tk.StringVar()
        step_types = ["Water", "Steam", "RPM", "Wash Time", "Drain", "Operator Call", "Chemical Dosing", "Jet Spray", "Extraction", "Cycle End"]
        ttk.Combobox(add_step_frame, textvariable=self.new_step_type, values=step_types, state="readonly", width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(add_step_frame, text="Add Step", command=self.add_step).pack(side=tk.LEFT, padx=5)

        # --- Dynamic Editor Area ---
        self.dynamic_editor = ttk.Frame(self.editor_frame, padding=10)
        self.dynamic_editor.grid(row=2, column=0, sticky="nsew", pady=10)
        
        # Placeholder for when no step is selected
        self.no_step_label = ttk.Label(self.dynamic_editor, text="Select a step to edit or add a new one.", font=('Helvetica', 11, 'italic'))
        self.no_step_label.pack()
        
        # --- Save Buttons ---
        save_frame = ttk.Frame(self.editor_frame)
        save_frame.grid(row=3, column=0, sticky="sew", pady=10)
        save_frame.grid_columnconfigure((0,1), weight=1)
        
        self.save_step_btn = ttk.Button(save_frame, text="Save Changes to Step", command=self.save_step, style="Start.TButton", state="disabled")
        self.save_step_btn.grid(row=0, column=0, sticky="ew", padx=5, ipady=10)
        
        self.save_all_btn = ttk.Button(save_frame, text="SAVE ALL RECIPES TO FILE", command=self.save_all_recipes_to_file)
        self.save_all_btn.grid(row=0, column=1, sticky="ew", padx=5, ipady=10)
        
        self.on_show() # Initial load

    def on_show(self):
        """Called when page is raised to the top."""
        self.load_recipe_list()
        self.load_step_list()

    def load_recipe_list(self):
        """Populates the recipe listbox."""
        self.recipe_listbox.delete(0, END)
        for i, recipe in enumerate(self.controller.recipes_data['recipes']):
            self.recipe_listbox.insert(END, f"{i+1:02d}: {recipe['name']}")
        
        self.recipe_listbox.select_set(self.current_recipe_index) # Reselect current
        self.recipe_listbox.see(self.current_recipe_index)

    def on_recipe_select(self, event):
        """User selected a new recipe."""
        if not self.recipe_listbox.curselection():
            return
        self.current_recipe_index = self.recipe_listbox.curselection()[0]
        self.current_step_index = -1 # Reset step selection
        self.load_step_list()
        self.build_step_editor() # Clear editor

    def rename_recipe(self):
        """Renames the currently selected recipe."""
        if self.current_recipe_index < 0:
            return
            
        recipe = self.controller.recipes_data['recipes'][self.current_recipe_index]
        new_name = simpledialog.askstring("Rename Recipe", "Enter new recipe name:",
                                          initialvalue=recipe['name'])
        if new_name and new_name != recipe['name']:
            recipe['name'] = new_name
            self.load_recipe_list() # Refresh list
            print(f"Renamed recipe {self.current_recipe_index} to '{new_name}'")

    def load_step_list(self):
        """Populates the step listbox based on the current recipe."""
        self.step_listbox.delete(0, END)
        recipe = self.controller.recipes_data['recipes'][self.current_recipe_index]
        steps = recipe.get('steps', [])
        
        self.step_list_label.config(text=f"Steps: {len(steps)} / {MAX_STEPS}")
        
        for i, step in enumerate(steps):
            step_type = step.get('type', 'Unknown')
            step_desc = f"Step {i+1}: {step_type}"
            
            # Add a short description
            if step_type == "Water":
                step_desc += f" ({step.get('value', 0)}L, {step.get('source', 'cold')})"
            elif step_type == "Steam":
                step_desc += f" ({step.get('value', 0)}°C, {step.get('source', 'indirect')})"
            elif step_type == "Wash Time" or step_type == "Drain":
                step_desc += f" ({step.get('value', 0)} min)"
            elif step_type == "RPM":
                step_desc += f" ({step.get('value', 0)} RPM)"
                
            self.step_listbox.insert(END, step_desc)

        if self.current_step_index >= 0 and self.current_step_index < len(steps):
            self.step_listbox.select_set(self.current_step_index)
            self.step_listbox.see(self.current_step_index)
        else:
            self.current_step_index = -1
            self.build_step_editor() # Clear editor

    def on_step_select(self, event):
        """User selected a step."""
        if not self.step_listbox.curselection():
            self.current_step_index = -1
        else:
            self.current_step_index = self.step_listbox.curselection()[0]
        self.build_step_editor() # Rebuild editor for this step

    def add_step(self):
        """Adds a new step to the current recipe."""
        step_type = self.new_step_type.get()
        if not step_type:
            messagebox.showwarning("No Type", "Please select a step type to add.")
            return

        recipe = self.controller.recipes_data['recipes'][self.current_recipe_index]
        steps = recipe.get('steps', [])
        
        if len(steps) >= MAX_STEPS:
            messagebox.showerror("Limit Reached", f"Cannot add more than {MAX_STEPS} steps.")
            return
            
        # Create a default structure for the new step
        new_step = {
            "type": step_type,
            "value": 10, # Default value (10L, 10°C, 10 min, 10 RPM)
            "source": "cold" if step_type == "Water" else "indirect",
            "parallel_temp": 0,
            "parallel_rpm": 0
        }
        
        if step_type == "Steam":
            new_step["value"] = 90 # Better default for steam
        elif step_type == "Extraction":
            new_step["value"] = 1 # Default 1 minute for I3 stage
            new_step["direction"] = "fwd" # Default direction
            new_step["brake_time"] = 1 # Default 1 minute braking stage
        elif step_type == "Operator Call":
            new_step["value"] = 1 # 1 minute duration
            
        steps.append(new_step)
        recipe['steps'] = steps
        
        self.current_step_index = len(steps) - 1 # Select the new step
        self.load_step_list()
        self.build_step_editor()
        print(f"Added step {self.current_step_index + 1} to recipe {self.current_recipe_index + 1}")

    def delete_step(self):
        """Deletes the selected step."""
        if self.current_step_index < 0:
            messagebox.showwarning("No Step", "Please select a step to delete.")
            return
        
        if not messagebox.askyesno("Delete", "Are you sure you want to delete this step?"):
            return

        recipe = self.controller.recipes_data['recipes'][self.current_recipe_index]
        steps = recipe.get('steps', [])
        
        del steps[self.current_step_index]
        
        self.current_step_index = -1 # Deselect
        self.load_step_list()
        self.build_step_editor() # Clear editor

    def move_step(self, direction):
        """Moves the selected step up (-1) or down (+1)."""
        if self.current_step_index < 0:
            messagebox.showwarning("No Step", "Please select a step to move.")
            return
            
        idx = self.current_step_index
        new_idx = idx + direction
        
        recipe = self.controller.recipes_data['recipes'][self.current_recipe_index]
        steps = recipe.get('steps', [])
        
        if 0 <= new_idx < len(steps):
            # Swap items
            steps[idx], steps[new_idx] = steps[new_idx], steps[idx]
            
            self.current_step_index = new_idx # Follow the selection
            self.load_step_list()
            self.build_step_editor()
        
    def clear_editor(self):
        """Destroys all widgets in the dynamic editor frame."""
        if self.current_editor_frame:
            self.current_editor_frame.destroy()
        self.current_editor_frame = None
        self.step_editor_vars = {}
        self.no_step_label.pack() # Show placeholder
        self.save_step_btn.config(state="disabled")
        
    def build_step_editor(self):
        """Creates the editor UI for the currently selected step."""
        self.clear_editor() # Clear previous widgets
        
        if self.current_step_index < 0:
            return # No step selected, editor is cleared

        try:
            step_data = self.controller.recipes_data['recipes'][self.current_recipe_index]['steps'][self.current_step_index]
            step_type = step_data.get('type')
        except IndexError:
            return # Step no longer exists

        self.no_step_label.pack_forget() # Hide placeholder
        self.save_step_btn.config(state="normal")
        
        self.current_editor_frame = ttk.Frame(self.dynamic_editor)
        self.current_editor_frame.pack(fill=tk.BOTH, expand=True)
        self.current_editor_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(self.current_editor_frame, text=f"Edit Step {self.current_step_index + 1}: {step_type}", font=('Helvetica', 12, 'bold')).grid(row=0, column=0, columnspan=2, pady=5, sticky="w")
        
        # --- Create Main Value / Source fields based on type ---
        row = 1
        if step_type == "Water":
            self.step_editor_vars['value'] = tk.StringVar(value=step_data.get('value', 100))
            self.add_editor_field(row, "Volume (Ltr):", self.step_editor_vars['value'])
            row += 1
            self.step_editor_vars['source'] = tk.StringVar(value=step_data.get('source', 'cold'))
            self.add_editor_radio(row, "Source:", self.step_editor_vars['source'], ["cold", "hot"])
        
        elif step_type == "Steam":
            self.step_editor_vars['value'] = tk.StringVar(value=step_data.get('value', 90))
            self.add_editor_field(row, "Set Temp (°C):", self.step_editor_vars['value'])
            row += 1
            self.step_editor_vars['source'] = tk.StringVar(value=step_data.get('source', 'indirect'))
            self.add_editor_radio(row, "Source:", self.step_editor_vars['source'], ["direct", "indirect"])

        elif step_type == "RPM":
            self.step_editor_vars['value'] = tk.StringVar(value=step_data.get('value', 50))
            self.add_editor_field(row, "Set RPM (0-100):", self.step_editor_vars['value'])

        elif step_type == "Extraction":
            self.step_editor_vars['value'] = tk.StringVar(value=step_data.get('value', 1))
            self.add_editor_field(row, "Extraction Time (min):", self.step_editor_vars['value'])
            row += 1
            
            self.step_editor_vars['direction'] = tk.StringVar(value=step_data.get('direction', 'fwd'))
            self.add_editor_radio(row, "Direction:", self.step_editor_vars['direction'], ["fwd", "rev"])
            row += 1
            
            self.step_editor_vars['brake_time'] = tk.StringVar(value=step_data.get('brake_time', 1))
            self.add_editor_field(row, "Brake Time (min):", self.step_editor_vars['brake_time'])
            row += 1
            
            ttk.Label(self.current_editor_frame, text="Note: Brake slows machine linearly after I3 completes.\nPreceding stages follow System settings.", 
                     font=('Helvetica', 9, 'italic')).grid(row=row, column=1, sticky="w")
            row += 1

        elif step_type == "Wash Time" or step_type == "Drain" or step_type == "Operator Call" or step_type == "Chemical Dosing" or step_type == "Jet Spray":
            self.step_editor_vars['value'] = tk.StringVar(value=step_data.get('value', 10))
            self.add_editor_field(row, "Duration (min):", self.step_editor_vars['value'])
        
        elif step_type == "Cycle End":
            # Cycle End doesn't need any parameters - it just triggers the completion
            ttk.Label(self.current_editor_frame, text="Cycle End will trigger immediately and stop the machine\nwith a completion alarm.", 
                     foreground="#10b981", font=('Helvetica', 10)).grid(row=row, column=0, columnspan=2, sticky="w", pady=5)
            
        else:
            ttk.Label(self.current_editor_frame, text=f"Editor not implemented for '{step_type}'").grid(row=row, column=0)
        
        row += 1
        
        # --- Separator ---
        ttk.Separator(self.current_editor_frame, orient=tk.HORIZONTAL).grid(row=row, column=0, columnspan=2, sticky="ew", pady=15)
        row += 1

        # --- Parallel Tasks (COMMON TO ALL STEPS) ---
        ttk.Label(self.current_editor_frame, text="Parallel Tasks (Run during this step)", font=('Helvetica', 12, 'bold')).grid(row=row, column=0, columnspan=2, sticky="w", pady=5)
        row += 1

        self.step_editor_vars['parallel_temp'] = tk.StringVar(value=step_data.get('parallel_temp', 0))
        self.add_editor_field(row, "Maintain Temp (°C):", self.step_editor_vars['parallel_temp'])
        row += 1
        
        self.step_editor_vars['parallel_rpm'] = tk.StringVar(value=step_data.get('parallel_rpm', 0))
        self.add_editor_field(row, "Maintain RPM (0-100):", self.step_editor_vars['parallel_rpm'])
        row += 1

    def add_editor_field(self, row, label, string_var):
        """Helper to add a Label + Entry row to the current editor."""
        ttk.Label(self.current_editor_frame, text=label, anchor=tk.W).grid(row=row, column=0, sticky="w", padx=5, pady=2)
        ttk.Entry(self.current_editor_frame, textvariable=string_var, width=15).grid(row=row, column=1, sticky="ew", padx=5, pady=2)

    def add_editor_radio(self, row, label, string_var, options):
        """Helper to add a Label + Radiobutton row."""
        ttk.Label(self.current_editor_frame, text=label, anchor=tk.W).grid(row=row, column=0, sticky="w", padx=5, pady=2)
        
        radio_frame = ttk.Frame(self.current_editor_frame)
        radio_frame.grid(row=row, column=1, sticky="ew")
        for option in options:
            ttk.Radiobutton(radio_frame, text=option.capitalize(), variable=string_var, value=option).pack(side=tk.LEFT, padx=10)

    def save_step(self):
        """Saves the data from the editor fields back into the main data structure."""
        if self.current_step_index < 0 or not self.step_editor_vars:
            messagebox.showwarning("No Step", "No step is selected to save.")
            return

        try:
            recipe = self.controller.recipes_data['recipes'][self.current_recipe_index]
            step = recipe['steps'][self.current_step_index]
            step_type = step.get('type')
            
            # --- Save all possible fields ---
            if 'value' in self.step_editor_vars:
                try:
                    step['value'] = float(self.step_editor_vars['value'].get())
                except ValueError:
                    step['value'] = self.step_editor_vars['value'].get()
            
            if 'source' in self.step_editor_vars:
                step['source'] = self.step_editor_vars['source'].get()
                
            if 'fwd_time' in self.step_editor_vars:
                step['fwd_time'] = int(float(self.step_editor_vars['fwd_time'].get()))
            if 'rev_time' in self.step_editor_vars:
                step['rev_time'] = int(float(self.step_editor_vars['rev_time'].get()))
            if 'stop_time' in self.step_editor_vars:
                step['stop_time'] = int(float(self.step_editor_vars['stop_time'].get()))
            
            if 'parallel_temp' in self.step_editor_vars:
                step['parallel_temp'] = float(self.step_editor_vars['parallel_temp'].get())
            if 'parallel_rpm' in self.step_editor_vars:
                step['parallel_rpm'] = int(float(self.step_editor_vars['parallel_rpm'].get()))
            
            if 'direction' in self.step_editor_vars:
                step['direction'] = self.step_editor_vars['direction'].get()
            
            if 'brake_time' in self.step_editor_vars:
                step['brake_time'] = float(self.step_editor_vars['brake_time'].get())
            
            
            print(f"Saved step {self.current_step_index + 1} for recipe {self.current_recipe_index + 1}")
            
            # Refresh the step list to show new description
            self.load_step_list()
            
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save step. Check values.\nError: {e}")
    
    def update_status(self, status):
        """Update status (not used in recipe editor, but required by interface)."""
        pass
            
    def save_all_recipes_to_file(self):
        """Saves the entire recipe data structure to recipes.json."""
        if messagebox.askyesno("Save All", "Are you sure you want to save all recipes to file? This will overwrite the file."):
            self.controller.logic.save_recipes()
            messagebox.showinfo("File Saved", f"All recipes saved to {RECIPE_FILE}")
            print("All recipes saved to file.")


class CalibrationPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        ttk.Label(self, text="Machine Calibration & PID Tuning", style="Header.TLabel").grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        # Main container with two columns
        main_container = ttk.Frame(self)
        main_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=2)
        main_container.grid_columnconfigure(1, weight=1)

        # --- LEFT COLUMN: Settings ---
        frame = ttk.Frame(main_container, padding=20)
        frame.grid(row=0, column=0, sticky="nw", padx=(0, 10))
        frame.grid_columnconfigure(1, weight=1)

        self.vars = {
            "water_multiplier": tk.StringVar(value=self.controller.config_data.get("water_multiplier", 1.0)),
            "temp_offset": tk.StringVar(value=self.controller.config_data.get("temp_offset", 0.0)),
            "vfd_scale": tk.StringVar(value=self.controller.config_data.get("vfd_scale", 10.23)),
            "temp_cutoff_offset": tk.StringVar(value=self.controller.config_data.get("temp_cutoff_offset", 2.0)),
            "pid_p": tk.StringVar(value=self.controller.config_data.get("pid_p", 5.0)),
            "pid_i": tk.StringVar(value=self.controller.config_data.get("pid_i", 0.1)),
            "pid_d": tk.StringVar(value=self.controller.config_data.get("pid_d", 1.0))
        }

        # Calibration
        ttk.Label(frame, text="Water Count Multiplier:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=8)
        ttk.Entry(frame, textvariable=self.vars["water_multiplier"], width=15).grid(row=0, column=1, sticky=tk.W, padx=5, pady=8)
        ttk.Label(frame, text="(Pulses per Liter)").grid(row=0, column=2, sticky=tk.W, padx=10)

        ttk.Label(frame, text="Temperature Offset:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=8)
        ttk.Entry(frame, textvariable=self.vars["temp_offset"], width=15).grid(row=1, column=1, sticky=tk.W, padx=5, pady=8)
        ttk.Label(frame, text="(Calibration correction)").grid(row=1, column=2, sticky=tk.W, padx=10)

        ttk.Label(frame, text="VFD Scale (0-100%):").grid(row=2, column=0, sticky=tk.W, padx=5, pady=8)
        ttk.Entry(frame, textvariable=self.vars["vfd_scale"], width=15).grid(row=2, column=1, sticky=tk.W, padx=5, pady=8)
        
        # Temp PID
        ttk.Separator(frame, orient=tk.HORIZONTAL).grid(row=3, column=0, columnspan=3, sticky="ew", pady=15)
        ttk.Label(frame, text="Temperature PID & Overshoot Control", font=('Segoe UI', 11, 'bold')).grid(row=4, column=0, columnspan=3, sticky="w", pady=(0, 10))
        
        ttk.Label(frame, text="Cut-off Offset (°C):").grid(row=5, column=0, sticky=tk.W, padx=5, pady=8)
        ttk.Entry(frame, textvariable=self.vars["temp_cutoff_offset"], width=15).grid(row=5, column=1, sticky=tk.W, padx=5, pady=8)
        ttk.Label(frame, text="(Closes steam early to prevent overshoot)").grid(row=5, column=2, sticky=tk.W, padx=10)

        ttk.Label(frame, text="Proportional (P):").grid(row=6, column=0, sticky=tk.W, padx=5, pady=8)
        ttk.Entry(frame, textvariable=self.vars["pid_p"], width=15).grid(row=6, column=1, sticky=tk.W, padx=5, pady=8)
        
        ttk.Label(frame, text="Integral (I):").grid(row=7, column=0, sticky=tk.W, padx=5, pady=8)
        ttk.Entry(frame, textvariable=self.vars["pid_i"], width=15).grid(row=7, column=1, sticky=tk.W, padx=5, pady=8)
        
        ttk.Label(frame, text="Derivative (D):").grid(row=8, column=0, sticky=tk.W, padx=5, pady=8)
        ttk.Entry(frame, textvariable=self.vars["pid_d"], width=15).grid(row=8, column=1, sticky=tk.W, padx=5, pady=8)

        save_btn = ttk.Button(frame, text="SAVE AND APPLY SETTINGS", command=self.save_config, style="Start.TButton", padding=15)
        save_btn.grid(row=9, column=0, columnspan=3, pady=30, ipady=15, sticky="ew")

        # --- RIGHT COLUMN: Input Signal Status & PLC Connection ---
        signal_frame = ttk.LabelFrame(main_container, text="Machine Connectivity & Signals", padding=15, relief="groove", borderwidth=1)
        signal_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        signal_frame.grid_columnconfigure(0, weight=1)
        
        # PLC Connection Status (Primary Indicator)
        plc_conn_frame = ttk.Frame(signal_frame)
        plc_conn_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        plc_conn_frame.grid_columnconfigure(1, weight=1)
        
        self.plc_indicator = tk.Canvas(plc_conn_frame, width=24, height=24, bg="#374151", highlightthickness=0)
        self.plc_indicator.pack(side=tk.LEFT, padx=(0, 10))
        self.plc_indicator_circle = self.plc_indicator.create_oval(2, 2, 22, 22, fill="#ef4444", outline="#4b5563", width=2)
        
        ttk.Label(plc_conn_frame, text="PLC Connection Status", font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT)
        
        ttk.Separator(signal_frame, orient=tk.HORIZONTAL).grid(row=1, column=0, sticky="ew", pady=10)
        
        # Input Signals Sub-header
        ttk.Label(signal_frame, text="Input Signals", font=('Segoe UI', 10, 'italic')).grid(row=2, column=0, sticky="w", pady=(5, 5))
        
        inputs_container = ttk.Frame(signal_frame)
        inputs_container.grid(row=3, column=0, sticky="nsew")
        
        self.signal_vars = {
            "door_open": tk.BooleanVar(value=False),
            "home_pos": tk.BooleanVar(value=True),
            "vfd_fault": tk.BooleanVar(value=False)
        }
        
        self.signal_labels = {}
        
        # Door Open Signal
        door_frame = ttk.Frame(inputs_container)
        door_frame.grid(row=0, column=0, sticky="ew", pady=5)
        door_frame.grid_columnconfigure(1, weight=1)
        
        self.door_indicator = tk.Canvas(door_frame, width=18, height=18, bg="#374151", highlightthickness=0)
        self.door_indicator.pack(side=tk.LEFT, padx=(0, 10))
        self.door_indicator_circle = self.door_indicator.create_oval(2, 2, 16, 16, fill="#6b7280", outline="#4b5563", width=2)
        
        ttk.Label(door_frame, text="Door Open", font=('Segoe UI', 10)).pack(side=tk.LEFT)
        
        # Home Position Signal
        home_frame = ttk.Frame(inputs_container)
        home_frame.grid(row=1, column=0, sticky="ew", pady=5)
        home_frame.grid_columnconfigure(1, weight=1)
        
        self.home_indicator = tk.Canvas(home_frame, width=18, height=18, bg="#374151", highlightthickness=0)
        self.home_indicator.pack(side=tk.LEFT, padx=(0, 10))
        self.home_indicator_circle = self.home_indicator.create_oval(2, 2, 16, 16, fill="#10b981", outline="#4b5563", width=2)
        
        ttk.Label(home_frame, text="Home Position", font=('Segoe UI', 10)).pack(side=tk.LEFT)
        
        # VFD Fault Signal
        vfd_frame = ttk.Frame(inputs_container)
        vfd_frame.grid(row=2, column=0, sticky="ew", pady=5)
        vfd_frame.grid_columnconfigure(1, weight=1)
        
        self.vfd_indicator = tk.Canvas(vfd_frame, width=18, height=18, bg="#374151", highlightthickness=0)
        self.vfd_indicator.pack(side=tk.LEFT, padx=(0, 10))
        self.vfd_indicator_circle = self.vfd_indicator.create_oval(2, 2, 16, 16, fill="#6b7280", outline="#4b5563", width=2)
        
        ttk.Label(vfd_frame, text="VFD Fault", font=('Segoe UI', 10)).pack(side=tk.LEFT)

    def update_status(self, status):
        """Update input signal indicators from status."""
        # Update PLC connection status
        connected = status.get('connected', True) # Default True for mock
        plc_color = "#10b981" if connected else "#ef4444"
        self.plc_indicator.itemconfig(self.plc_indicator_circle, fill=plc_color)
        
        # Update door open indicator
        door_open = status.get('door_open', False)
        door_color = "#ef4444" if door_open else "#6b7280"  # Red if open, gray if closed
        self.door_indicator.itemconfig(self.door_indicator_circle, fill=door_color)
        
        # Update home position indicator
        home_pos = status.get('home_pos', True)
        home_color = "#10b981" if home_pos else "#f59e0b"  # Green if home, yellow if not
        self.home_indicator.itemconfig(self.home_indicator_circle, fill=home_color)
        
        # Update VFD fault indicator
        vfd_fault = status.get('vfd_fault', False)
        vfd_color = "#ef4444" if vfd_fault else "#6b7280"  # Red if fault, gray if ok
        self.vfd_indicator.itemconfig(self.vfd_indicator_circle, fill=vfd_color)

    def on_show(self):
        """Called when page is raised to the top."""
        # Load fresh config data
        self.controller.config_data = self.controller.logic.load_config()
        for key, var in self.vars.items():
            var.set(self.controller.config_data.get(key, 0.0))

    def save_config(self):
        """Saves config to file and sends to Machine."""
        try:
            # Validate and collect all values
            new_config = {
                "water_multiplier": float(self.vars["water_multiplier"].get()),
                "temp_offset": float(self.vars["temp_offset"].get()),
                "vfd_scale": float(self.vars["vfd_scale"].get()),
                "temp_cutoff_offset": float(self.vars["temp_cutoff_offset"].get()),
                "pid_p": float(self.vars["pid_p"].get()),
                "pid_i": float(self.vars["pid_i"].get()),
                "pid_d": float(self.vars["pid_d"].get())
            }
            
            # Update the controller's main config data
            self.controller.config_data.update(new_config)
            
            # Save to JSON file via logic
            self.controller.logic.save_config()
            
            # Send to PLC
            self.controller.send_command({
                "command": "set_config",
                "data": self.controller.config_data
            })
            
            messagebox.showinfo("Success", "Configuration saved and sent to machine.")
            print("Config saved and sent to PLC.")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values for all settings.")



class DataLogPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        ttk.Label(self, text="Data Log (Resets every 24h)", style="Header.TLabel").grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        main_frame = ttk.Frame(self, padding=20)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=2)
        main_frame.grid_rowconfigure(0, weight=1)


        # --- Log Display ---
        log_display_frame = ttk.Frame(main_frame, padding=10, relief="groove", borderwidth=2)
        log_display_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        ttk.Label(log_display_frame, text="24h Totals", font=('Helvetica', 14, 'bold')).grid(row=0, column=0, columnspan=2, pady=10)

        self.log_vars = {
            "Total Water": tk.StringVar(value="-- L"),
            "Total Drains": tk.StringVar(value="--"),
            "Total Run Time": tk.StringVar(value="-- hr"),
            "Last Reset": tk.StringVar(value="--"),
        }
        
        row = 1
        for key, var in self.log_vars.items():
            ttk.Label(log_display_frame, text=f"{key}:", font=('Helvetica', 12, 'bold')).grid(row=row, column=0, sticky=tk.W, padx=5, pady=5)
            ttk.Label(log_display_frame, textvariable=var, font=('Helvetica', 12)).grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)
            row += 1
            
        reset_btn = ttk.Button(log_display_frame, text="Reset Logs Now", command=self.reset_logs, style="Stop.TButton")
        reset_btn.grid(row=row, column=0, columnspan=2, sticky="ew", padx=10, pady=20)


        # --- Fault List ---
        fault_frame = ttk.Frame(main_frame, padding=10, relief="groove", borderwidth=2)
        fault_frame.grid(row=0, column=1, sticky="nsew", padx=10)
        fault_frame.grid_rowconfigure(1, weight=1)
        fault_frame.grid_columnconfigure(0, weight=1)
        
        ttk.Label(fault_frame, text="Fault History", font=('Helvetica', 14, 'bold')).grid(row=0, column=0, sticky="w", pady=10)

        fault_scrollbar = ttk.Scrollbar(fault_frame, orient=tk.VERTICAL)
        self.fault_listbox = Listbox(fault_frame, yscrollcommand=fault_scrollbar.set, height=20, font=('Helvetica', 10))
        fault_scrollbar.config(command=self.fault_listbox.yview)
        
        self.fault_listbox.grid(row=1, column=0, sticky="nsew")
        fault_scrollbar.grid(row=1, column=1, sticky="ns")
        
        clear_faults_btn = ttk.Button(fault_frame, text="Clear Fault History", command=self.clear_fault_history)
        clear_faults_btn.grid(row=2, column=0, columnspan=2, sticky="ew", padx=0, pady=10)

    def on_show(self):
        """Called when page is raised to the top."""
        # Load fresh data from file
        self.controller.datalog_data = self.controller.check_datalog_reset(load_json(DATALOG_FILE))
        
        self.log_vars["Total Water"].set(f"{self.controller.datalog_data.get('total_water_24h', 0.0):.1f} L")
        self.log_vars["Total Drains"].set(f"{self.controller.datalog_data.get('total_drains_24h', 0)}")
        self.log_vars["Total Run Time"].set(f"{self.controller.datalog_data.get('total_run_time_hr_24h', 0.0):.1f} hr")
        
        last_reset_time = self.controller.datalog_data.get('last_reset_time', 0)
        last_reset_str = datetime.fromtimestamp(last_reset_time).strftime("%Y-%m-%d %H:%M:%S")
        self.log_vars["Last Reset"].set(last_reset_str)
        
        self.fault_listbox.delete(0, END)
        faults = self.controller.datalog_data.get('faults', [])
        for fault in reversed(faults): # Show newest first
            self.fault_listbox.insert(0, fault)

    def reset_logs(self):
        """Manually resets the 24h counters."""
        if not messagebox.askyesno("Reset", "Are you sure you want to reset the 24h log counters? This will not clear the fault history."):
            return
            
        print("Manually resetting 24h logs.")
        current_time = time.time()
        self.controller.datalog_data["total_water_24h"] = 0.0
        self.controller.datalog_data["total_drains_24h"] = 0
        self.controller.datalog_data["total_run_time_hr_24h"] = 0.0
        self.controller.datalog_data["last_reset_time"] = current_time
        
        self.controller.logic.save_datalog()
        self.on_show()

    def clear_fault_history(self):
        """Clears only the fault list."""
        if not messagebox.askyesno("Clear Faults", "Are you sure you want to clear the fault history? This cannot be undone."):
            return
        
        print("Clearing fault history.")
        self.controller.datalog_data["faults"] = []
        self.controller.logic.save_datalog()
        self.on_show()


class SystemPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        ttk.Label(self, text="System Settings", style="Header.TLabel").grid(row=0, column=0, pady=10, padx=10, sticky="w")
        
        main_frame = ttk.Frame(self, padding=20)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(0, weight=1)

        # --- Rotation Settings ---
        rot_frame = ttk.LabelFrame(main_frame, text="Default Rotation Settings (Auto Mode)", padding=25, relief="groove", borderwidth=1)
        rot_frame.grid(row=0, column=0, sticky="nw", padx=10, pady=10)
        rot_frame.grid_columnconfigure(1, weight=1)

        self.rot_vars = {
            "fwd_time": tk.StringVar(value=self.controller.config_data.get("fwd_time", 15)),
            "rev_time": tk.StringVar(value=self.controller.config_data.get("rev_time", 15)),
            "stop_time": tk.StringVar(value=self.controller.config_data.get("stop_time", 5))
        }

        rot_labels = [
            ("fwd_time", "Forward Time (sec):"),
            ("rev_time", "Reverse Time (sec):"),
            ("stop_time", "Stop Time (sec):")
        ]

        row = 0
        for key, label in rot_labels:
            ttk.Label(rot_frame, text=label, font=('Segoe UI', 12, 'bold')).grid(row=row, column=0, sticky=tk.W, padx=10, pady=15)
            ttk.Entry(rot_frame, textvariable=self.rot_vars[key], width=15, font=('Segoe UI', 12)).grid(row=row, column=1, sticky=tk.W, padx=20, pady=15)
            row += 1

        ttk.Button(rot_frame, text="SAVE ROTATION SETTINGS", command=self.save_rotation_settings, style="Start.TButton").grid(row=row, column=0, columnspan=2, sticky="ew", padx=10, pady=30, ipady=15)

        # --- Extraction Sequence Settings (New Section) ---
        ext_frame = ttk.LabelFrame(main_frame, text="Extraction Sequence Settings (D7-I3)", padding=15, relief="groove", borderwidth=1)
        ext_frame.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=10, pady=10)
        
        headers = ["Stage", "Register", "Speed (RPM)", "Wait Time (s)"]
        for col, text in enumerate(headers):
            ttk.Label(ext_frame, text=text, font=('Segoe UI', 10, 'bold')).grid(row=0, column=col, padx=5, pady=5)

        self.ext_vars = []
        registers = ["D7", "D8", "D9", "D10", "I1", "I2", "I3"]
        default_speeds = [30, 60, 100, 200, 400, 600, 800]
        default_times = [30, 30, 60, 60, 120, 120, 120]

        # Get existing config or use defaults
        config_ext = self.controller.config_data.get("extraction_sequence", [])
        
        for i, reg in enumerate(registers):
            row_idx = i + 1
            ttk.Label(ext_frame, text=f"Stage {i+1}").grid(row=row_idx, column=0, padx=5, pady=2)
            ttk.Label(ext_frame, text=reg, font=('Segoe UI', 10, 'bold')).grid(row=row_idx, column=1, padx=5, pady=2)
            
            # Speed Var
            speed_val = config_ext[i]["speed"] if i < len(config_ext) else default_speeds[i]
            speed_var = tk.StringVar(value=str(speed_val))
            ttk.Entry(ext_frame, textvariable=speed_var, width=10).grid(row=row_idx, column=2, padx=5, pady=2)
            
            # Time Var
            time_val = config_ext[i]["time"] if i < len(config_ext) else default_times[i]
            time_var = tk.StringVar(value=str(time_val))
            ttk.Entry(ext_frame, textvariable=time_var, width=10).grid(row=row_idx, column=3, padx=5, pady=2)
            
            self.ext_vars.append({"reg": reg, "speed": speed_var, "time": time_var})

        ttk.Button(ext_frame, text="SAVE EXTRACTION TABLE", command=self.save_extraction_settings, style="Start.TButton").grid(row=len(registers)+1, column=0, columnspan=4, sticky="ew", padx=10, pady=20, ipady=10)

    def on_show(self):
        """Called when page is raised to the top."""
        # Refresh Rotation
        self.rot_vars["fwd_time"].set(self.controller.config_data.get("fwd_time", 15))
        self.rot_vars["rev_time"].set(self.controller.config_data.get("rev_time", 15))
        self.rot_vars["stop_time"].set(self.controller.config_data.get("stop_time", 5))
        
        # Refresh Extraction
        config_ext = self.controller.config_data.get("extraction_sequence", [])
        if config_ext:
            for i, var_set in enumerate(self.ext_vars):
                if i < len(config_ext):
                    var_set["speed"].set(str(config_ext[i]["speed"]))
                    var_set["time"].set(str(config_ext[i]["time"]))

    def save_extraction_settings(self):
        """Saves the extraction table to config."""
        try:
            sequence = []
            for var_set in self.ext_vars:
                sequence.append({
                    "reg": var_set["reg"],
                    "speed": int(float(var_set["speed"].get())),
                    "time": int(float(var_set["time"].get()))
                })
            
            self.controller.config_data["extraction_sequence"] = sequence
            self.controller.logic.save_config()
            
            self.controller.send_command({
                "command": "set_config",
                "data": self.controller.config_data
            })
            
            messagebox.showinfo("Saved", "Extraction sequence settings saved.")
            print("Extraction sequence saved.")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers in the extraction table.")

    def save_rotation_settings(self):
        """Saves rotation settings to config."""
        try:
            self.controller.config_data["fwd_time"] = int(float(self.rot_vars["fwd_time"].get()))
            self.controller.config_data["rev_time"] = int(float(self.rot_vars["rev_time"].get()))
            self.controller.config_data["stop_time"] = int(float(self.rot_vars["stop_time"].get()))
            
            # Save to file
            self.controller.logic.save_config()
            
            # Send to PLC
            self.controller.send_command({
                "command": "set_config",
                "data": self.controller.config_data
            })
            
            messagebox.showinfo("Saved", "Rotation settings saved and applied to machine.")
            print("Rotation settings saved.")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for rotation times.")

    def update_status(self, status):
        """Live update if a log event comes in."""
        pass


if __name__ == "__main__":
    app = HMI_App()
    app.mainloop()