import tkinter as tk
from tkinter import ttk, messagebox
import requests
import time
from datetime import datetime
import threading

class IndiaWeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time India Weather App")
        self.root.geometry("700x550")
        self.root.configure(bg="#f0f4f8")
        
        # API Configuration
        self.api_key = ""  # User needs to enter their own API key
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
        
        # Major Indian Cities by State (focused on India only)
        self.indian_cities = {
            "Andhra Pradesh": ["Visakhapatnam", "Vijayawada", "Tirupati"],
            "Arunachal Pradesh": ["Itanagar"],
            "Assam": ["Guwahati", "Dibrugarh"],
            "Bihar": ["Patna"],
            "Chhattisgarh": ["Raipur"],
            "Delhi": ["Delhi"],
            "Goa": ["Panaji", "Margao"],
            "Gujarat": ["Ahmedabad", "Surat"],
            "Haryana": ["Gurugram", "Faridabad"],
            "Himachal Pradesh": ["Shimla"],
            "Jammu and Kashmir": ["Srinagar", "Jammu"],
            "Jharkhand": ["Ranchi"],
            "Karnataka": ["Bengaluru", "Mysuru"],
            "Kerala": ["Thiruvananthapuram", "Kochi"],
            "Madhya Pradesh": ["Bhopal", "Indore"],
            "Maharashtra": ["Mumbai", "Pune", "Nagpur"],
            "Manipur": ["Imphal"],
            "Meghalaya": ["Shillong"],
            "Mizoram": ["Aizawl"],
            "Nagaland": ["Kohima"],
            "Odisha": ["Bhubaneswar"],
            "Punjab": ["Chandigarh", "Amritsar"],
            "Rajasthan": ["Jaipur", "Jodhpur"],
            "Sikkim": ["Gangtok"],
            "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai"],
            "Telangana": ["Hyderabad"],
            "Tripura": ["Agartala"],
            "Uttar Pradesh": ["Lucknow", "Kanpur", "Varanasi"],
            "Uttarakhand": ["Dehradun"],
            "West Bengal": ["Kolkata"]
        }
        
        self.create_widgets()
        
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="🌤️ Real-Time India Weather", 
                              font=("Helvetica", 18, "bold"), bg="#f0f4f8", fg="#1e3a8a")
        title_label.pack(pady=15)
        
        # API Key Frame
        api_frame = tk.Frame(self.root, bg="#f0f4f8")
        api_frame.pack(pady=5, fill="x", padx=20)
        
        tk.Label(api_frame, text="OpenWeatherMap API Key:", bg="#f0f4f8").pack(anchor="w")
        self.api_entry = tk.Entry(api_frame, width=50, show="*", font=("Arial", 10))
        self.api_entry.pack(pady=5)
        tk.Button(api_frame, text="Save Key", command=self.save_api_key, 
                 bg="#3b82f6", fg="white").pack()
        
        # State Selection
        state_frame = tk.Frame(self.root, bg="#f0f4f8")
        state_frame.pack(pady=10, fill="x", padx=20)
        
        tk.Label(state_frame, text="Select State:", bg="#f0f4f8", font=("Arial", 11)).pack(anchor="w")
        self.state_var = tk.StringVar()
        self.state_combo = ttk.Combobox(state_frame, textvariable=self.state_var, 
                                       values=list(self.indian_cities.keys()), state="readonly", width=40)
        self.state_combo.pack(pady=5)
        self.state_combo.bind("<<ComboboxSelected>>", self.update_city_combo)
        
        # City Selection
        city_frame = tk.Frame(self.root, bg="#f0f4f8")
        city_frame.pack(pady=5, fill="x", padx=20)
        
        tk.Label(city_frame, text="Select City:", bg="#f0f4f8", font=("Arial", 11)).pack(anchor="w")
        self.city_var = tk.StringVar()
        self.city_combo = ttk.Combobox(city_frame, textvariable=self.city_var, state="readonly", width=40)
        self.city_combo.pack(pady=5)
        
        # Buttons
        btn_frame = tk.Frame(self.root, bg="#f0f4f8")
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text="🔄 Get Weather", command=self.fetch_weather, 
                 bg="#10b981", fg="white", font=("Arial", 11, "bold"), width=15).pack(side="left", padx=10)
        
        tk.Button(btn_frame, text="Auto Refresh (60s)", command=self.toggle_auto_refresh, 
                 bg="#f59e0b", fg="white", font=("Arial", 11)).pack(side="left", padx=10)
        
        # Weather Display Area
        self.weather_frame = tk.Frame(self.root, bg="white", relief="solid", bd=1)
        self.weather_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        self.city_label = tk.Label(self.weather_frame, text="Select a city to view weather", 
                                  font=("Helvetica", 14, "bold"), bg="white")
        self.city_label.pack(pady=10)
        
        self.temp_label = tk.Label(self.weather_frame, text="", font=("Helvetica", 36), bg="white", fg="#1e40af")
        self.temp_label.pack(pady=5)
        
        self.condition_label = tk.Label(self.weather_frame, text="", font=("Arial", 14), bg="white", fg="#334155")
        self.condition_label.pack(pady=5)
        
        self.details_label = tk.Label(self.weather_frame, text="", font=("Arial", 11), bg="white", justify="left")
        self.details_label.pack(pady=10, padx=20)
        
        self.last_updated = tk.Label(self.weather_frame, text="", font=("Arial", 9), bg="white", fg="gray")
        self.last_updated.pack(pady=5)
        
        # Status
        self.status_label = tk.Label(self.root, text="Ready", bg="#f0f4f8", fg="gray")
        self.status_label.pack(pady=5)
        
        self.auto_refresh = False
        self.refresh_thread = None
    
    def save_api_key(self):
        self.api_key = self.api_entry.get().strip()
        if self.api_key:
            messagebox.showinfo("Success", "API Key saved successfully!")
        else:
            messagebox.showwarning("Warning", "Please enter a valid API key from openweathermap.org")
    
    def update_city_combo(self, event=None):
        state = self.state_var.get()
        if state:
            self.city_combo['values'] = self.indian_cities[state]
            self.city_combo.set("")
    
    def fetch_weather(self):
        if not self.api_key:
            messagebox.showerror("Error", "Please enter your OpenWeatherMap API Key first!")
            return
        
        city = self.city_var.get()
        if not city:
            messagebox.showwarning("Warning", "Please select a city!")
            return
        
        self.status_label.config(text="Fetching weather...", fg="blue")
        self.root.update()
        
        try:
            params = {
                'q': city + ',IN',
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            data = response.json()
            
            if response.status_code == 200:
                self.display_weather(data, city)
            else:
                error_msg = data.get('message', 'Unknown error')
                messagebox.showerror("API Error", f"Error: {error_msg}")
                self.status_label.config(text="Error occurred", fg="red")
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to fetch weather: {str(e)}")
            self.status_label.config(text="Connection failed", fg="red")
    
    def display_weather(self, data, city):
        try:
            temp = data['main']['temp']
            feels_like = data['main']['feels_like']
            humidity = data['main']['humidity']
            pressure = data['main']['pressure']
            description = data['weather'][0]['description'].capitalize()
            wind_speed = data['wind']['speed']
            
            # Update labels
            self.city_label.config(text=f"{city}, India")
            self.temp_label.config(text=f"{temp}°C")
            self.condition_label.config(text=description)
            
            details = f"""
Feels like: {feels_like}°C
Humidity: {humidity}%
Pressure: {pressure} hPa
Wind Speed: {wind_speed} m/s
            """
            self.details_label.config(text=details.strip())
            
            current_time = datetime.now().strftime("%d %B %Y, %I:%M %p")
            self.last_updated.config(text=f"Last updated: {current_time}")
            
            self.status_label.config(text="Weather updated successfully", fg="green")
            
        except Exception as e:
            self.status_label.config(text="Display error", fg="red")
    
    def toggle_auto_refresh(self):
        if not self.auto_refresh:
            if not self.api_key or not self.city_var.get():
                messagebox.showwarning("Warning", "Enter API key and select a city first!")
                return
            self.auto_refresh = True
            self.refresh_thread = threading.Thread(target=self.auto_refresh_loop, daemon=True)
            self.refresh_thread.start()
            messagebox.showinfo("Auto Refresh", "Auto refresh started (every 60 seconds)")
        else:
            self.auto_refresh = False
            messagebox.showinfo("Auto Refresh", "Auto refresh stopped")
    
    def auto_refresh_loop(self):
        while self.auto_refresh:
            self.fetch_weather()
            time.sleep(60)

# Main execution
if __name__ == "__main__":
    root = tk.Tk()
    app = IndiaWeatherApp(root)
    root.mainloop()