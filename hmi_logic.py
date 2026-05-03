# hmi_logic.py - Logic and data management for HMI

import json
import time
import threading
import queue
from datetime import datetime

# --- CONFIGURATION ---
RECIPE_FILE = 'recipes.json'
CONFIG_FILE = 'config.json'
DATALOG_FILE = 'datalog.json'
MAX_RECIPES = 50
MAX_STEPS = 100

class PLCInterface:
    def __init__(self, status_callback=None):
        self.status_callback = status_callback
        self.recipes_data = self.load_recipes()
        self.config_data = self.load_config()
        self.datalog_data = self.check_datalog_reset(self.load_datalog())
        self.save_datalog()  # Save potential reset

        # Mock PLC state
        self.mock_state = {
            'mode': 'Idle',
            'recipe_name': '--',
            'temp': 25.0,
            'target_temp': 0.0,
            'current_rpm': 0,
            'target_rpm': 0,
            'water_pulses': 0,
            'target_water_pulses': 0,
            'door_open': False,
            'home_pos': True,
            'vfd_fault': False,
            'current_step': -1,
            'total_steps': 0,
            'step_time_left': 0,
            'total_time_elapsed': 0,
            'current_recipe': None,
            'step_start_time': 0,
            'recipe_start_time': 0,
            'unloading_active': False,
            'unloading_fwd_time': 0,
            'unloading_rev_time': 0,
            'unloading_start_time': 0,
            'extraction_stage': -1,
            'extraction_stage_start': 0
        }
        
        self.mock_config = {
            'water_multiplier': 1.0, 
            'temp_offset': 0.0, 
            'vfd_scale': 10.23,
            'fwd_time': 15,
            'rev_time': 15,
            'stop_time': 5,
            'temp_cutoff_offset': 2.0,
            'pid_p': 5.0,
            'pid_i': 0.1,
            'pid_d': 1.0,
            'extraction_sequence': [
                {"reg": "D7", "speed": 30, "time": 30},
                {"reg": "D8", "speed": 60, "time": 30},
                {"reg": "D9", "speed": 100, "time": 60},
                {"reg": "D10", "speed": 200, "time": 60},
                {"reg": "I1", "speed": 400, "time": 120},
                {"reg": "I2", "speed": 600, "time": 120},
                {"reg": "I3", "speed": 800, "time": 120}
            ]
        }
        
        # Flag to track cycle end for UI notification
        self.cycle_end_reached = False
        
        # Queues for communication
        self.command_queue = queue.Queue()
        
        # Start mock thread
        self.mock_thread = threading.Thread(target=self._mock_thread, daemon=True)
        self.mock_thread.start()

    def send_command(self, command_dict):
        """Send a command to the mock PLC."""
        self.command_queue.put(command_dict)
        print(f"PLC Command: {command_dict}")

    def get_status(self):
        """Get current PLC status."""
        return self.mock_state.copy()

    def _mock_thread(self):
        """Mock PLC simulator thread."""
        print("Starting mock PLC simulator...")
        
        last_status_time = time.time()
        
        while True:
            try:
                # Process incoming commands
                try:
                    command = self.command_queue.get_nowait()
                    self._handle_command(command)
                    self.command_queue.task_done()
                except queue.Empty:
                    pass
                
                # Send periodic status updates
                current_time = time.time()
                if current_time - last_status_time >= 1.0:  # Update every second
                    self._update_mock_state()
                    if self.status_callback:
                        self.status_callback(self.mock_state)
                    last_status_time = current_time
                
                time.sleep(0.1)  # Small delay to prevent CPU hogging
                
            except Exception as e:
                print(f"Mock thread error: {e}")
                break
        
        print("Mock PLC simulator stopped.")

    def _handle_command(self, command):
        """Handle commands sent to the mock PLC."""
        cmd = command.get('command')
        
        if cmd == 'set_config':
            self.mock_config = command.get('data', {})
            print(f"Mock PLC: Received config: {self.mock_config}")
            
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
            print(f"Mock PLC: Set mode to {mode}")
            if self.status_callback:
                self.status_callback(self.mock_state)
            
        elif cmd == 'load_recipe':
            recipe_data = command.get('recipe_data', command.get('recipe', {}))
            recipe_name = recipe_data.get('name', 'Unknown')
            steps = recipe_data.get('steps', [])
            
            self.mock_state['recipe_name'] = recipe_name
            self.mock_state['total_steps'] = len(steps)
            self.mock_state['current_recipe'] = recipe_data
            self.mock_state['current_step'] = -1  # Not started yet
            self.cycle_end_reached = False  # Reset flag when new recipe is loaded
            print(f"Mock PLC: Loaded recipe '{recipe_name}' with {len(steps)} steps")
            if self.status_callback:
                self.status_callback(self.mock_state)

        elif cmd == 'update_current_recipe':
            recipe_data = command.get('recipe_data', {})
            steps = recipe_data.get('steps', [])
            current_step = command.get('current_step', self.mock_state.get('current_step', -1))

            self.mock_state['recipe_name'] = recipe_data.get('name', self.mock_state.get('recipe_name', '--'))
            self.mock_state['total_steps'] = len(steps)
            self.mock_state['current_recipe'] = recipe_data
            if isinstance(current_step, int) and current_step >= 0:
                self.mock_state['current_step'] = current_step
                self.mock_state['step_start_time'] = time.time()

                if current_step < len(steps):
                    step = steps[current_step]
                    step_type = step.get('type')
                    if step_type in ['Wash Time', 'Drain', 'Operator Call']:
                        step_duration = step.get('value', 10) * 60
                    else:
                        step_duration = step.get('fwd_time', 60) + step.get('rev_time', 0) + step.get('stop_time', 0)
                    if step_duration <= 0:
                        step_duration = 60
                    self.mock_state['step_time_left'] = step_duration

                    # Update live targets based on the edited step
                    if step_type == 'Steam':
                        self.mock_state['target_temp'] = step.get('value', 0)
                    else:
                        self.mock_state['target_temp'] = step.get('parallel_temp', 25.0)
                    self.mock_state['target_rpm'] = step.get('parallel_rpm', 0)
                    if step_type == 'Water':
                        target_vol = step.get('value', 0)
                        multiplier = self.mock_config.get('water_multiplier', 1.0)
                        self.mock_state['target_water_pulses'] = target_vol * multiplier
                    else:
                        self.mock_state['target_water_pulses'] = 0

            print("Mock PLC: Updated current recipe during run")
            if self.status_callback:
                self.status_callback(self.mock_state)
            
        elif cmd == 'auto_start':
            if self.mock_state['current_recipe'] and self.mock_state['total_steps'] > 0:
                self.mock_state['mode'] = 'Auto Run'
                self.mock_state['current_step'] = 0
                self.mock_state['step_start_time'] = time.time()
                self.mock_state['recipe_start_time'] = time.time()
                self.cycle_end_reached = False  # Reset flag for new recipe run
                
                # Reset extraction stage if first step is Extraction
                step = self.mock_state['current_recipe']['steps'][0]
                if step.get('type') == 'Extraction':
                    self.mock_state['extraction_stage'] = 0
                    self.mock_state['extraction_stage_start'] = time.time()
                else:
                    self.mock_state['extraction_stage'] = -1
                
                print("Mock PLC: Started auto run")
            if self.status_callback:
                self.status_callback(self.mock_state)
            
        elif cmd == 'auto_pause':
            if self.mock_state['mode'] == 'Auto Run':
                self.mock_state['mode'] = 'Paused'
                print("Mock PLC: Paused auto run")
            if self.status_callback:
                self.status_callback(self.mock_state)
            
        elif cmd == 'auto_resume':
            if self.mock_state['mode'] == 'Paused':
                self.mock_state['mode'] = 'Auto Run'
                print("Mock PLC: Resumed auto run")
            if self.status_callback:
                self.status_callback(self.mock_state)
            
        elif cmd == 'auto_stop':
            self.mock_state['mode'] = 'Idle'
            self.mock_state['recipe_name'] = '--'
            self.mock_state['current_step'] = -1
            self.mock_state['current_recipe'] = None
            self.cycle_end_reached = False  # Reset flag when recipe is stopped
            print("Mock PLC: Stopped auto run and cleared recipe")
            if self.status_callback:
                self.status_callback(self.mock_state)
            
        elif cmd == 'auto_step_skip':
            if self.mock_state['mode'] in ['Auto Run', 'Paused'] and self.mock_state['current_step'] < self.mock_state['total_steps'] - 1:
                self.mock_state['current_step'] += 1
                self.mock_state['step_start_time'] = time.time()
                print(f"Mock PLC: Skipped to step {self.mock_state['current_step'] + 1}")
            if self.status_callback:
                self.status_callback(self.mock_state)
            
        elif cmd == 'auto_step_back':
            if self.mock_state['mode'] in ['Auto Run', 'Paused'] and self.mock_state['current_step'] > 0:
                self.mock_state['current_step'] -= 1
                self.mock_state['step_start_time'] = time.time()
                
                # Reset extraction stage if new step is Extraction
                step = self.mock_state['current_recipe']['steps'][self.mock_state['current_step']]
                if step.get('type') == 'Extraction':
                    self.mock_state['extraction_stage'] = 0
                    self.mock_state['extraction_stage_start'] = time.time()
                else:
                    self.mock_state['extraction_stage'] = -1
                
                print(f"Mock PLC: Went back to step {self.mock_state['current_step'] + 1}")
            if self.status_callback:
                self.status_callback(self.mock_state)
            
        elif cmd == 'manual_control':
            # Handle manual control commands
            output = command.get('output')
            state = command.get('state', 0)
            if output == 'drain':
                print(f"Mock PLC: Manual drain {'ON' if state else 'OFF'}")
            elif output == 'hot_water':
                print(f"Mock PLC: Manual hot water {'ON' if state else 'OFF'}")
            elif output == 'cold_water':
                print(f"Mock PLC: Manual cold water {'ON' if state else 'OFF'}")
            elif output == 'direct_steam':
                print(f"Mock PLC: Manual direct steam {'ON' if state else 'OFF'}")
            elif output == 'indirect_steam':
                print(f"Mock PLC: Manual indirect steam {'ON' if state else 'OFF'}")
            elif output == 'door_open':
                self.mock_state['door_open'] = bool(state)
                print(f"Mock PLC: Manual door open {'ON' if state else 'OFF'}")
            elif output == 'door_close':
                self.mock_state['door_open'] = not bool(state)
                print(f"Mock PLC: Manual door close {'ON' if state else 'OFF'}")
            elif output == 'tilt_up':
                print(f"Mock PLC: Manual tilt up {'ON' if state else 'OFF'}")
            elif output == 'tilt_down':
                print(f"Mock PLC: Manual tilt down {'ON' if state else 'OFF'}")
            elif output == 'fwd':
                print(f"Mock PLC: Manual forward {'ON' if state else 'OFF'}")
            elif output == 'rev':
                print(f"Mock PLC: Manual reverse {'ON' if state else 'OFF'}")
            elif output == 'alarm':
                print(f"Mock PLC: Manual alarm {'ON' if state else 'OFF'}")
            elif output == 'dosing':
                print(f"Mock PLC: Manual dosing {'ON' if state else 'OFF'}")
                
        elif cmd == 'manual_rpm':
            rpm = command.get('rpm', 0)
            self.mock_state['target_rpm'] = rpm
            print(f"Mock PLC: Set manual RPM to {rpm}")
            
        elif cmd == 'manual_unloading':
            fwd_time = command.get('fwd_time', 0)
            rev_time = command.get('rev_time', 0)
            print(f"Mock PLC: Starting manual unloading - Forward: {fwd_time}s, Reverse: {rev_time}s")
            # Store unloading state for simulation
            self.mock_state['unloading_active'] = True
            self.mock_state['unloading_fwd_time'] = fwd_time
            self.mock_state['unloading_rev_time'] = rev_time
            self.mock_state['unloading_start_time'] = time.time()
            
        elif cmd == 'manual_unloading_stop':
            print("Mock PLC: Stopping manual unloading")
            self.mock_state['unloading_active'] = False

    def _update_mock_state(self):
        """Update the mock PLC state for simulation."""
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
                if step.get('type') == 'Steam':
                    target_temp = step.get('value', 0)
                else:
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
                
                step_type = step.get('type')
                if step_type in ['Wash Time', 'Drain', 'Operator Call']:
                    step_duration = step.get('value', 10) * 60  # value in minutes
                elif step_type == 'Extraction':
                    # Calculate total extraction time from all 7 stages
                    sequence = self.mock_config.get('extraction_sequence', [])
                    if sequence:
                        # D7-I2 use times from sequence (SECONDS)
                        # I3 (last stage) uses step value (MINUTES converted to seconds)
                        total = 0
                        for i in range(len(sequence) - 1):
                            total += sequence[i].get('time', 30)
                        
                        # Add the I3 time from the recipe step
                        total += step.get('value', 1) * 60
                        
                        # Add the brake time from the recipe step
                        total += step.get('brake_time', 1) * 60
                        
                        step_duration = total
                    else:
                        step_duration = 300 # Default 5 mins total
                else:
                    # Use global rotation settings for all other steps
                    fwd = self.mock_config.get('fwd_time', 15)
                    rev = self.mock_config.get('rev_time', 15)
                    stop = self.mock_config.get('stop_time', 5)
                    step_duration = fwd + rev + stop
                    
                if step_duration <= 0 and step_type != 'Cycle End':
                    step_duration = 60  # Default 60 seconds if no time specified
                
                temp_diff = target_temp - self.mock_state['temp']
                if temp_diff > 0:
                    # Heating simulation with Overshoot Control
                    cutoff = self.mock_config.get('temp_cutoff_offset', 2.0)
                    if self.mock_state['temp'] < (target_temp - cutoff):
                        # Steam valve FULL OPEN
                        self.mock_state['temp'] += 0.05
                    else:
                        # Steam valve CLOSED (Residual heat rise)
                        # The rise slows down as we approach target
                        residual_gain = max(0, (target_temp - self.mock_state['temp']) / 10.0)
                        self.mock_state['temp'] += 0.01 * residual_gain
                elif temp_diff < -2: # Natural cooling if much hotter
                    self.mock_state['temp'] -= 0.01
        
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
                    step_duration = step.get('value', 10) * 60
                else:
                    # Use global rotation settings for all other steps
                    fwd = self.mock_config.get('fwd_time', 15)
                    rev = self.mock_config.get('rev_time', 15)
                    stop = self.mock_config.get('stop_time', 5)
                    step_duration = fwd + rev + stop
                
                if step_duration <= 0 and step_type != 'Cycle End':
                    step_duration = 60
                
                elapsed = time.time() - self.mock_state['step_start_time']
                self.mock_state['step_time_left'] = max(0, step_duration - elapsed)
                
                # Auto-advance to next step when time is up
                if step_type == 'Extraction' and elapsed < step_duration:
                    # Handle sub-stage progression within Extraction
                    sequence = self.mock_config.get('extraction_sequence', [])
                    if sequence:
                        stage_idx = self.mock_state.get('extraction_stage', 0)
                        if stage_idx < len(sequence):
                            # Current stage duration
                            if stage_idx == len(sequence) - 1: # Final Stage (I3)
                                stage_dur = step.get('value', 1) * 60 # Convert min to sec from recipe
                            else: # Preceding stages (D7-I2)
                                stage_dur = sequence[stage_idx].get('time', 30) # From System settings
                            
                            stage_elapsed = time.time() - self.mock_state.get('extraction_stage_start', time.time())
                            
                            # Set current target RPM based on stage
                            self.mock_state['target_rpm'] = sequence[stage_idx].get('speed', 30)
                            
                            # Log that drain is open and direction is active
                            direction = step.get('direction', 'fwd').upper()
                            print(f"Mock PLC: Extraction Active - Drain: OPEN, Direction: {direction}, RPM: {self.mock_state['target_rpm']}")
                            
                            if stage_elapsed >= stage_dur and stage_idx < len(sequence): # Allow index to go to len(sequence) for braking
                                # Advance to next sub-stage
                                self.mock_state['extraction_stage'] += 1
                                self.mock_state['extraction_stage_start'] = time.time()
                                if self.mock_state['extraction_stage'] < len(sequence):
                                    print(f"Mock PLC: Extraction advanced to stage {self.mock_state['extraction_stage'] + 1} ({sequence[self.mock_state['extraction_stage']]['reg']})")
                                else:
                                    print("Mock PLC: Extraction entering BRAKING stage")
                        
                        elif stage_idx == len(sequence):
                            # Braking Stage: Linear slowdown
                            brake_dur = step.get('brake_time', 1) * 60
                            stage_elapsed = time.time() - self.mock_state.get('extraction_stage_start', time.time())
                            
                            # Get the final speed from I3 (stage 6)
                            i3_speed = sequence[len(sequence)-1].get('speed', 800)
                            
                            # Calculate linear ramp down to 0
                            remaining_ratio = max(0, (brake_dur - stage_elapsed) / brake_dur) if brake_dur > 0 else 0
                            self.mock_state['target_rpm'] = int(i3_speed * remaining_ratio)
                            
                            if stage_elapsed >= brake_dur:
                                print("Mock PLC: Braking complete")
                                self.mock_state['target_rpm'] = 0
                                # The step will advance in the next check since elapsed >= step_duration

                if elapsed >= step_duration:
                    # Check if current step is Cycle End
                    if step_type == 'Cycle End':
                        # Machine stops and triggers alarm
                        self.mock_state['mode'] = 'Idle'
                        self.mock_state['current_step'] = -1
                        self.cycle_end_reached = True  # Set flag to trigger popup
                        print("Mock PLC: Cycle End reached - Process Complete")
                    elif current_step < self.mock_state['total_steps'] - 1:
                        self.mock_state['current_step'] += 1
                        self.mock_state['step_start_time'] = time.time()
                        
                        # Reset extraction stage if NEXT step is Extraction
                        next_step = self.mock_state['current_recipe']['steps'][self.mock_state['current_step']]
                        if next_step.get('type') == 'Extraction':
                            self.mock_state['extraction_stage'] = 0
                            self.mock_state['extraction_stage_start'] = time.time()
                        else:
                            self.mock_state['extraction_stage'] = -1
                            
                        print(f"Mock PLC: Advanced to step {self.mock_state['current_step'] + 1}")
                    else:
                        # Recipe complete
                        self.mock_state['mode'] = 'Idle'
                        self.mock_state['current_step'] = -1
                        print("Mock PLC: Recipe completed")
            
            # Update total elapsed time
            if self.mock_state['recipe_start_time'] > 0:
                self.mock_state['total_time_elapsed'] = time.time() - self.mock_state['recipe_start_time']

    # --- DATA HELPER FUNCTIONS ---
    def load_recipes(self):
        """Safely load recipes JSON."""
        try:
            with open(RECIPE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Ensure recipe file has the correct number of recipes
                if "recipes" not in data:
                    data = {"recipes": []}
                
                # Ensure we have exactly MAX_RECIPES slots
                num_recipes = len(data["recipes"])
                if num_recipes < MAX_RECIPES:
                    # Add missing recipe slots
                    for i in range(num_recipes, MAX_RECIPES):
                        data["recipes"].append({"name": f"Recipe {i+1}", "steps": []})
                elif num_recipes > MAX_RECIPES:
                    # Truncate if there are too many
                    data["recipes"] = data["recipes"][:MAX_RECIPES]
                return data
        except (FileNotFoundError, json.JSONDecodeError):
            # File not found or is corrupt, create default structure
            return {"recipes": [{"name": f"Recipe {i+1}", "steps": []} for i in range(MAX_RECIPES)]}

    def save_recipes(self):
        """Save recipes to JSON."""
        try:
            with open(RECIPE_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.recipes_data, f, indent=4)
        except IOError as e:
            print(f"Error saving recipes: {e}")

    def load_config(self):
        """Load config JSON."""
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"water_multiplier": 1.0, "temp_offset": 0.0, "vfd_scale": 10.23}

    def save_config(self):
        """Save config to JSON."""
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, indent=4)
        except IOError as e:
            print(f"Error saving config: {e}")

    def load_datalog(self):
        """Load datalog JSON."""
        try:
            with open(DATALOG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"total_water_24h": 0.0, "total_drains_24h": 0, "total_run_time_hr_24h": 0.0, "last_reset_time": time.time(), "faults": []}

    def save_datalog(self):
        """Save datalog to JSON."""
        try:
            with open(DATALOG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.datalog_data, f, indent=4)
        except IOError as e:
            print(f"Error saving datalog: {e}")

    def check_datalog_reset(self, log_data):
        """Checks if 24 hours have passed and resets log data if so."""
        current_time = time.time()
        last_reset = log_data.get("last_reset_time", current_time)
        if (current_time - last_reset) > 86400: # 86400 seconds = 24 hours
            log_data["total_water_24h"] = 0.0
            log_data["total_drains_24h"] = 0
            log_data["total_run_time_hr_24h"] = 0.0
            log_data["last_reset_time"] = current_time
        return log_data

    def update_log_data(self, log_entry):
        """Updates the datalog data from a log message."""
        log_type = log_entry.get("type")
        if log_type == "water":
            self.datalog_data["total_water_24h"] += log_entry.get("value", 0.0)
        elif log_type == "drain":
            self.datalog_data["total_drains_24h"] += 1
        elif log_type == "run_time":
            # Reported in seconds
            self.datalog_data["total_run_time_hr_24h"] += log_entry.get("value", 0.0) / 3600.0
        elif log_type == "fault":
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            fault_msg = log_entry.get("value", "Unknown Fault")
            self.datalog_data["faults"].append(f"{timestamp} - {fault_msg}")
        
        # Save immediately
        self.save_datalog()

    def save_all_data(self):
        """Utility to save all data files."""
        try:
            self.save_recipes()
            self.save_config()
            self.save_datalog()
            print("All data saved.")
        except Exception as e:
            print(f"Error during final save: {e}")