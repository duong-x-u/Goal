import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
from database import DatabaseManager, Goal
from ai import AIEvaluator
from utils import Timer
from typing import Callable

class GoalTab:
    def __init__(self, parent, db: DatabaseManager, ai: AIEvaluator, update_header_callback: Callable):
        self.db = db
        self.ai = ai
        self.update_header = update_header_callback
        self.timer = Timer()
        self.current_goal_id = None
        
        self.frame = ttk.Frame(parent)
        self.create_widgets()
        self.load_goals()
    
    def create_widgets(self):
        """Tạo UI components"""
        # Main container
        main_container = tk.PanedWindow(self.frame, orient=tk.HORIZONTAL, sashwidth=5, bg="#cccccc")
        main_container.pack(fill='both', expand=True)
        
        # Left panel - Create Goal
        left_panel = tk.Frame(main_container, bg="white", width=400)
        main_container.add(left_panel, minsize=350)
        
        self.create_goal_form(left_panel)
        
        # Right panel - Goals List
        right_panel = tk.Frame(main_container, bg="white")
        main_container.add(right_panel, minsize=600)
        
        self.create_goals_list(right_panel)
    
    def create_goal_form(self, parent):
        """Form tạo mục tiêu"""
        # Title
        title_frame = tk.Frame(parent, bg="#4a90e2", height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="➕ Tạo mục tiêu mới", 
                font=("Arial", 16, "bold"),
                bg="#4a90e2", fg="white").pack(pady=15)
        
        # Form
        form_frame = tk.Frame(parent, bg="white", padx=20, pady=20)
        form_frame.pack(fill='both', expand=True)
        
        # Tên mục tiêu
        tk.Label(form_frame, text="Tên mục tiêu:", font=("Arial", 10, "bold"),
                bg="white").pack(anchor='w', pady=(10, 5))
        self.title_entry = tk.Entry(form_frame, font=("Arial", 11), width=40)
        self.title_entry.pack(fill='x', pady=(0, 15))
        
        # Mô tả
        tk.Label(form_frame, text="Mô tả:", font=("Arial", 10, "bold"),
                bg="white").pack(anchor='w', pady=(0, 5))
        self.desc_text = scrolledtext.ScrolledText(form_frame, font=("Arial", 10), 
                                                   height=4, width=40, wrap=tk.WORD)
        self.desc_text.pack(fill='x', pady=(0, 15))
        
        # Loại
        tk.Label(form_frame, text="Loại mục tiêu:", font=("Arial", 10, "bold"),
                bg="white").pack(anchor='w', pady=(0, 5))
        self.category_var = tk.StringVar(value="Học bài")
        categories = ["Học bài", "Làm bài tập", "Ôn thi", "Đọc sách", "Dự án", "Khác"]
        category_combo = ttk.Combobox(form_frame, textvariable=self.category_var,
                                     values=categories, font=("Arial", 10), state='readonly')
        category_combo.pack(fill='x', pady=(0, 15))
        
        # Thời gian dự kiến
        tk.Label(form_frame, text="Thời gian dự kiến (phút):", font=("Arial", 10, "bold"),
                bg="white").pack(anchor='w', pady=(0, 5))
        self.duration_entry = tk.Entry(form_frame, font=("Arial", 11), width=40)
        self.duration_entry.insert(0, "60")
        self.duration_entry.pack(fill='x', pady=(0, 15))
        
        # Deadline
        tk.Label(form_frame, text="Deadline:", font=("Arial", 10, "bold"),
                bg="white").pack(anchor='w', pady=(0, 5))
        
        deadline_frame = tk.Frame(form_frame, bg="white")
        deadline_frame.pack(fill='x', pady=(0, 20))
        
        # Date
        self.deadline_date = tk.Entry(deadline_frame, font=("Arial", 10), width=12)
        self.deadline_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.deadline_date.pack(side='left', padx=(0, 10))
        
        # Time
        self.deadline_time = tk.Entry(deadline_frame, font=("Arial", 10), width=8)
        self.deadline_time.insert(0, "23:59")
        self.deadline_time.pack(side='left')
        
        tk.Label(deadline_frame, text="(YYYY-MM-DD HH:MM)", 
                font=("Arial", 8), bg="white", fg="gray").pack(side='left', padx=10)
        
        # Timer display
        timer_frame = tk.Frame(form_frame, bg="#ecf0f1", relief=tk.RIDGE, borderwidth=2)
        timer_frame.pack(fill='x', pady=(10, 20))
        
        tk.Label(timer_frame, text="⏱️ Timer:", font=("Arial", 11, "bold"),
                bg="#ecf0f1").pack(pady=(10, 5))
        
        self.timer_label = tk.Label(timer_frame, text="00:00:00",
                                   font=("Arial", 28, "bold"),
                                   bg="#ecf0f1", fg="#2c3e50")
        self.timer_label.pack(pady=(0, 10))
        
        # Buttons
        btn_frame = tk.Frame(form_frame, bg="white")
        btn_frame.pack(fill='x', pady=10)
        
        self.start_btn = tk.Button(btn_frame, text="▶️ Bắt đầu",
                                   command=self.start_goal,
                                   bg="#27ae60", fg="white",
                                   font=("Arial", 11, "bold"),
                                   cursor="hand2", relief=tk.FLAT, padx=20, pady=10)
        self.start_btn.pack(fill='x', pady=5)
        
        self.complete_btn = tk.Button(btn_frame, text="✅ Hoàn thành",
                                      command=self.complete_goal,
                                      bg="#e67e22", fg="white",
                                      font=("Arial", 11, "bold"),
                                      cursor="hand2", relief=tk.FLAT, padx=20, pady=10,
                                      state='disabled')
        self.complete_btn.pack(fill='x', pady=5)
        
        self.cancel_btn = tk.Button(btn_frame, text="❌ Hủy",
                                    command=self.cancel_goal,
                                    bg="#95a5a6", fg="white",
                                    font=("Arial", 11, "bold"),
                                    cursor="hand2", relief=tk.FLAT, padx=20, pady=10,
                                    state='disabled')
        self.cancel_btn.pack(fill='x', pady=5)
    
    def create_goals_list(self, parent):
        """Danh sách mục tiêu"""
        # Title
        title_frame = tk.Frame(parent, bg="#27ae60", height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="📋 Danh sách mục tiêu", 
                font=("Arial", 16, "bold"),
                bg="#27ae60", fg="white").pack(pady=15)
        
        # Filter
        filter_frame = tk.Frame(parent, bg="white", padx=20, pady=10)
        filter_frame.pack(fill='x')
        
        tk.Label(filter_frame, text="Lọc:", font=("Arial", 10),
                bg="white").pack(side='left', padx=(0, 10))
        
        self.filter_var = tk.StringVar(value="all")
        filter_options = [("Tất cả", "all"), ("Đang thực hiện", "in_progress"), 
                         ("Hoàn thành", "completed"), ("Đã hủy", "cancelled")]
        
        for text, value in filter_options:
            rb = tk.Radiobutton(filter_frame, text=text, variable=self.filter_var,
                               value=value, font=("Arial", 10), bg="white",
                               command=self.load_goals)
            rb.pack(side='left', padx=10)
        
        # Treeview
        tree_frame = tk.Frame(parent, bg="white", padx=20, pady=10)
        tree_frame.pack(fill='both', expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side='right', fill='y')
        
        # Tree columns
        columns = ("ID", "Tên", "Loại", "Trạng thái", "Thời gian", "Coins")
        self.goals_tree = ttk.Treeview(tree_frame, columns=columns, show='headings',
                                      yscrollcommand=scrollbar.set, height=20)
        
        scrollbar.config(command=self.goals_tree.yview)
        
        # Column headers
        self.goals_tree.heading("ID", text="ID")
        self.goals_tree.heading("Tên", text="Tên mục tiêu")
        self.goals_tree.heading("Loại", text="Loại")
        self.goals_tree.heading("Trạng thái", text="Trạng thái")
        self.goals_tree.heading("Thời gian", text="Thời gian")
        self.goals_tree.heading("Coins", text="Coins")
        
        # Column widths
        self.goals_tree.column("ID", width=50, anchor='center')
        self.goals_tree.column("Tên", width=250, anchor='w')
        self.goals_tree.column("Loại", width=100, anchor='center')
        self.goals_tree.column("Trạng thái", width=100, anchor='center')
        self.goals_tree.column("Thời gian", width=150, anchor='center')
        self.goals_tree.column("Coins", width=80, anchor='center')
        
        self.goals_tree.pack(fill='both', expand=True)
        
        # Double click to view details
        self.goals_tree.bind('<Double-1>', self.view_goal_details)
        
        # Context menu
        self.context_menu = tk.Menu(self.goals_tree, tearoff=0)
        self.context_menu.add_command(label="📝 Xem chi tiết", command=self.view_goal_details)
        self.context_menu.add_command(label="🗑️ Xóa", command=self.delete_goal)
        
        self.goals_tree.bind('<Button-3>', self.show_context_menu)
    
    def start_goal(self):
        """Bắt đầu thực hiện mục tiêu"""
        print("🔍 DEBUG: start_goal() được gọi!")
        title = self.title_entry.get().strip()
        description = self.desc_text.get("1.0", tk.END).strip()
        category = self.category_var.get()
        
        if not title:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập tên mục tiêu!")
            return
        
        try:
            duration = int(self.duration_entry.get())
            if duration <= 0:
                raise ValueError
        except:
            messagebox.showerror("Lỗi", "Thời gian dự kiến phải là số nguyên dương!")
            return
        
        try:
            deadline_str = f"{self.deadline_date.get()} {self.deadline_time.get()}"
            deadline = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M")
        except:
            messagebox.showerror("Lỗi", "Định dạng deadline không hợp lệ!")
            return
        
        # Tạo goal
        goal = Goal(
            id=None,
            title=title,
            description=description,
            category=category,
            start_time=datetime.now(),
            end_time=deadline,
            estimated_duration=duration,
            status="in_progress",
            created_at=datetime.now(),
            completed_at=None
        )
        
        goal_id = self.db.add_goal(goal)
        self.current_goal_id = goal_id
        
        # Start timer
        self.timer.start(callback=self.update_timer_display)
        
        # Update UI
        self.start_btn.config(state='disabled')
        self.complete_btn.config(state='normal')
        self.cancel_btn.config(state='normal')
        self.title_entry.config(state='disabled')
        self.desc_text.config(state='disabled')
        
        self.load_goals()
        messagebox.showinfo("Thành công", f"Đã bắt đầu mục tiêu: {title}\n⏱️ Chúc bạn tập trung!")
    
    def update_timer_display(self, time_str: str):
        """Cập nhật hiển thị timer"""
        self.timer_label.config(text=time_str)
    
    def complete_goal(self):
        """Hoàn thành mục tiêu"""
        if not self.current_goal_id:
            return
        
        # Stop timer
        self.timer.stop()
        
        # Lấy thông tin goal
        goals = self.db.get_all_goals()
        goal = next((g for g in goals if g.id == self.current_goal_id), None)
        
        if not goal:
            messagebox.showerror("Lỗi", "Không tìm thấy mục tiêu!")
            return
        
        # Show loading
        loading_window = tk.Toplevel(self.frame)
        loading_window.title("Đang xử lý...")
        loading_window.geometry("300x100")
        loading_window.transient(self.frame)
        loading_window.grab_set()
        
        tk.Label(loading_window, text="🤖 AI đang đánh giá...", 
                font=("Arial", 12)).pack(pady=30)
        loading_window.update()
        
        # AI evaluation
        try:
            coins, evaluation = self.ai.evaluate_goal(
                title=goal.title,
                description=goal.description,
                category=goal.category,
                estimated_duration=goal.estimated_duration,
                actual_start=goal.start_time,
                actual_end=datetime.now()
            )
        except Exception as e:
            loading_window.destroy()
            messagebox.showerror("Lỗi AI", f"Lỗi khi đánh giá: {str(e)}")
            coins, evaluation = 50, "Hoàn thành tốt!"
        
        loading_window.destroy()
        
        # Update database
        self.db.complete_goal(self.current_goal_id, coins, evaluation)
        
        # Show result
        result_msg = f"🎉 Xuất sắc!\n\n"
        result_msg += f"💰 Bạn nhận được: {coins} coins\n\n"
        result_msg += f"📝 Đánh giá:\n{evaluation}"
        
        messagebox.showinfo("Hoàn thành!", result_msg)
        
        # Reset form
        self.reset_form()
        self.load_goals()
        self.update_header()
    
    def cancel_goal(self):
        """Hủy mục tiêu"""
        if not self.current_goal_id:
            return
        
        if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn hủy mục tiêu này?"):
            self.timer.stop()
            self.db.update_goal(self.current_goal_id, status='cancelled')
            self.reset_form()
            self.load_goals()
    
    def reset_form(self):
        """Reset form về trạng thái ban đầu"""
        self.title_entry.delete(0, tk.END)
        self.title_entry.config(state='normal')
        self.desc_text.delete("1.0", tk.END)
        self.desc_text.config(state='normal')
        self.duration_entry.delete(0, tk.END)
        self.duration_entry.insert(0, "60")
        
        self.timer.reset()
        self.timer_label.config(text="00:00:00")
        self.current_goal_id = None
        
        self.start_btn.config(state='normal')
        self.complete_btn.config(state='disabled')
        self.cancel_btn.config(state='disabled')
    
    def load_goals(self):
        """Load danh sách mục tiêu"""
        # Clear tree
        for item in self.goals_tree.get_children():
            self.goals_tree.delete(item)
        
        # Get filter
        filter_status = self.filter_var.get()
        status = None if filter_status == "all" else filter_status
        
        # Load goals
        goals = self.db.get_all_goals(status=status)
        
        for goal in goals:
            # Format time
            if goal.completed_at:
                time_str = goal.completed_at.strftime("%Y-%m-%d %H:%M")
            else:
                time_str = goal.start_time.strftime("%Y-%m-%d %H:%M")
            
            # Status icon
            status_icons = {
                "in_progress": "⏳ Đang làm",
                "completed": "✅ Hoàn thành",
                "cancelled": "❌ Đã hủy"
            }
            status_text = status_icons.get(goal.status, goal.status)
            
            # Insert to tree
            self.goals_tree.insert('', 'end', values=(
                goal.id,
                goal.title,
                goal.category,
                status_text,
                time_str,
                f"{goal.coins_earned} 💰" if goal.coins_earned > 0 else "-"
            ))
    
    def view_goal_details(self, event=None):
        """Xem chi tiết mục tiêu"""
        selected = self.goals_tree.selection()
        if not selected:
            return
        
        item = self.goals_tree.item(selected[0])
        goal_id = item['values'][0]
        
        goals = self.db.get_all_goals()
        goal = next((g for g in goals if g.id == goal_id), None)
        
        if not goal:
            return
        
        # Detail window
        detail_window = tk.Toplevel(self.frame)
        detail_window.title(f"Chi tiết: {goal.title}")
        detail_window.geometry("500x600")
        detail_window.transient(self.frame)
        
        # Content
        frame = tk.Frame(detail_window, bg="white", padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        # Title
        tk.Label(frame, text=goal.title, font=("Arial", 16, "bold"),
                bg="white").pack(anchor='w', pady=(0, 10))
        
        # Info
        info_text = f"""
📂 Loại: {goal.category}
⏱️ Thời gian dự kiến: {goal.estimated_duration} phút
📅 Bắt đầu: {goal.start_time.strftime('%Y-%m-%d %H:%M')}
🎯 Deadline: {goal.end_time.strftime('%Y-%m-%d %H:%M')}
📊 Trạng thái: {goal.status}
"""
        
        if goal.completed_at:
            actual_duration = int((goal.completed_at - goal.start_time).total_seconds() / 60)
            info_text += f"✅ Hoàn thành: {goal.completed_at.strftime('%Y-%m-%d %H:%M')}\n"
            info_text += f"⏰ Thời gian thực tế: {actual_duration} phút\n"
            info_text += f"💰 Coins nhận được: {goal.coins_earned}\n"
        
        tk.Label(frame, text=info_text, font=("Arial", 10),
                bg="white", justify='left').pack(anchor='w', pady=(0, 15))
        
        # Description
        tk.Label(frame, text="📝 Mô tả:", font=("Arial", 11, "bold"),
                bg="white").pack(anchor='w', pady=(10, 5))
        
        desc_text = scrolledtext.ScrolledText(frame, font=("Arial", 10),
                                             height=6, wrap=tk.WORD)
        desc_text.insert("1.0", goal.description)
        desc_text.config(state='disabled')
        desc_text.pack(fill='x', pady=(0, 15))
        
        # AI Evaluation
        if goal.ai_evaluation:
            tk.Label(frame, text="🤖 Đánh giá AI:", font=("Arial", 11, "bold"),
                    bg="white").pack(anchor='w', pady=(10, 5))
            
            eval_text = scrolledtext.ScrolledText(frame, font=("Arial", 10),
                                                 height=5, wrap=tk.WORD, bg="#f0f4f8")
            eval_text.insert("1.0", goal.ai_evaluation)
            eval_text.config(state='disabled')
            eval_text.pack(fill='x', pady=(0, 15))
        
        # Close button
        tk.Button(frame, text="Đóng", command=detail_window.destroy,
                 bg="#95a5a6", fg="white", font=("Arial", 10, "bold"),
                 cursor="hand2", relief=tk.FLAT, padx=20, pady=10).pack(pady=10)
    
    def show_context_menu(self, event):
        """Hiển thị context menu"""
        try:
            self.goals_tree.selection_set(self.goals_tree.identify_row(event.y))
            self.context_menu.post(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
    
    def delete_goal(self):
        """Xóa mục tiêu"""
        selected = self.goals_tree.selection()
        if not selected:
            return
        
        item = self.goals_tree.item(selected[0])
        goal_id = item['values'][0]
        goal_title = item['values'][1]
        
        if messagebox.askyesno("Xác nhận xóa", f"Xóa mục tiêu: {goal_title}?"):
            self.db.delete_goal(goal_id)
            self.load_goals()
            messagebox.showinfo("Thành công", "Đã xóa mục tiêu!")