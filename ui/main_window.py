import tkinter as tk
from tkinter import ttk
from .goal_tab import GoalTab
from .grade_tab import GradeTab
from database import DatabaseManager
from ai import AIEvaluator

class MainWindow:
    def __init__(self):
        print("🔧 Initializing MainWindow...")
        self.root = tk.Tk()
        self.root.title("Dopamine Boost - Study Manager 🚀")
        self.root.geometry("1200x750")
        
        # Database & AI
        self.db = DatabaseManager()
        self.ai = AIEvaluator()
        print("✅ Database & AI initialized")
        
        # Style
        self.setup_style()
        
        # Header
        self.create_header()
        
        # Notebook (Tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tabs
        self.goal_tab = GoalTab(self.notebook, self.db, self.ai, self.update_header)
        self.grade_tab = GradeTab(self.notebook, self.db)
        
        self.notebook.add(self.goal_tab.frame, text="🎯 Mục tiêu")
        self.notebook.add(self.grade_tab.frame, text="📊 Bảng điểm")
        
        # Update header
        self.update_header()
    
    def setup_style(self):
        """Thiết lập style cho UI"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Colors
        bg_color = "#f0f4f8"
        primary_color = "#4a90e2"
        success_color = "#27ae60"
        
        self.root.configure(bg=bg_color)
        
        # Button style
        style.configure('Primary.TButton',
                       background=primary_color,
                       foreground='white',
                       font=('Arial', 10, 'bold'),
                       padding=10)
        
        style.configure('Success.TButton',
                       background=success_color,
                       foreground='white',
                       font=('Arial', 10, 'bold'),
                       padding=10)
    
    def create_header(self):
        """Tạo header với stats"""
        header_frame = tk.Frame(self.root, bg="#4a90e2", height=80)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(header_frame, 
                              text="✨ Dopamine Boost Manager",
                              font=("Arial", 20, "bold"),
                              bg="#4a90e2", fg="white")
        title_label.pack(side='left', padx=20, pady=20)
        
        # Stats frame
        stats_frame = tk.Frame(header_frame, bg="#4a90e2")
        stats_frame.pack(side='right', padx=20, pady=10)
        
        self.coins_label = tk.Label(stats_frame,
                                   text="💰 Coins: 0",
                                   font=("Arial", 14, "bold"),
                                   bg="#4a90e2", fg="#ffd700")
        self.coins_label.pack(side='left', padx=15)
        
        self.level_label = tk.Label(stats_frame,
                                   text="⭐ Level: 1",
                                   font=("Arial", 14, "bold"),
                                   bg="#4a90e2", fg="white")
        self.level_label.pack(side='left', padx=15)
        
        self.streak_label = tk.Label(stats_frame,
                                    text="🔥 Streak: 0 days",
                                    font=("Arial", 14, "bold"),
                                    bg="#4a90e2", fg="#ff6b6b")
        self.streak_label.pack(side='left', padx=15)
    
    def update_header(self):
        """Cập nhật header stats"""
        stats = self.db.get_user_stats()
        self.coins_label.config(text=f"💰 Coins: {stats.total_coins}")
        self.level_label.config(text=f"⭐ Level: {stats.current_level}")
        self.streak_label.config(text=f"🔥 Streak: {stats.streak_days} days")
    
    def run(self):
        """Chạy app"""
        self.root.mainloop()