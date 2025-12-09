import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
from database import DatabaseManager, Grade
from typing import Optional
import statistics

class GradeTab:
    def __init__(self, parent, db: DatabaseManager):
        self.db = db
        self.frame = ttk.Frame(parent)
        self.subjects = ["Toán", "Văn", "Anh", "Lý", "Hóa", "Sinh", "GDQP-AN", "Sử", "Tin"]
        self.current_year = datetime.now().year
        self.current_semester = 1 if datetime.now().month <= 6 else 2
        
        self.create_widgets()
        self.load_grades()
    
    def create_widgets(self):
        """Tạo UI components"""
        # Main container
        main_container = tk.PanedWindow(self.frame, orient=tk.HORIZONTAL, sashwidth=5, bg="#cccccc")
        main_container.pack(fill='both', expand=True)
        
        # Left panel - Add/Edit Grade
        left_panel = tk.Frame(main_container, bg="white", width=400)
        main_container.add(left_panel, minsize=350)
        
        self.create_grade_form(left_panel)
        
        # Right panel - Grades Table & Stats
        right_panel = tk.Frame(main_container, bg="white")
        main_container.add(right_panel, minsize=700)
        
        self.create_grades_table(right_panel)
    
    def create_grade_form(self, parent):
        """Form thêm/sửa điểm"""
        # Title
        title_frame = tk.Frame(parent, bg="#9b59b6", height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="📝 Quản lý điểm", 
                font=("Arial", 16, "bold"),
                bg="#9b59b6", fg="white").pack(pady=15)
        
        # Form
        form_frame = tk.Frame(parent, bg="white", padx=20, pady=20)
        form_frame.pack(fill='both', expand=True)
        
        # Year & Semester
        period_frame = tk.Frame(form_frame, bg="white")
        period_frame.pack(fill='x', pady=(10, 15))
        
        tk.Label(period_frame, text="Năm học:", font=("Arial", 10, "bold"),
                bg="white").pack(side='left', padx=(0, 10))
        
        self.year_var = tk.IntVar(value=self.current_year)
        year_spinbox = tk.Spinbox(period_frame, from_=2020, to=2030, 
                                  textvariable=self.year_var, width=10,
                                  font=("Arial", 10))
        year_spinbox.pack(side='left', padx=(0, 20))
        
        tk.Label(period_frame, text="Học kỳ:", font=("Arial", 10, "bold"),
                bg="white").pack(side='left', padx=(0, 10))
        
        self.semester_var = tk.IntVar(value=self.current_semester)
        tk.Radiobutton(period_frame, text="HK1", variable=self.semester_var,
                      value=1, bg="white", font=("Arial", 10)).pack(side='left', padx=5)
        tk.Radiobutton(period_frame, text="HK2", variable=self.semester_var,
                      value=2, bg="white", font=("Arial", 10)).pack(side='left', padx=5)
        
        # Subject
        tk.Label(form_frame, text="Môn học:", font=("Arial", 10, "bold"),
                bg="white").pack(anchor='w', pady=(10, 5))
        
        self.subject_var = tk.StringVar(value=self.subjects[0])
        subject_combo = ttk.Combobox(form_frame, textvariable=self.subject_var,
                                    values=self.subjects, font=("Arial", 10), 
                                    state='readonly')
        subject_combo.pack(fill='x', pady=(0, 15))
        
        # Grades entries
        grades_frame = tk.Frame(form_frame, bg="white")
        grades_frame.pack(fill='x', pady=10)
        
        # TX columns
        self.tx_entries = []
        for i in range(4):
            col_frame = tk.Frame(grades_frame, bg="white")
            col_frame.pack(side='left', padx=5, expand=True, fill='x')
            
            tk.Label(col_frame, text=f"TX{i+1}:", font=("Arial", 9, "bold"),
                    bg="white").pack()
            entry = tk.Entry(col_frame, font=("Arial", 10), width=8, justify='center')
            entry.pack()
            self.tx_entries.append(entry)
        
        # Midterm & Final
        exam_frame = tk.Frame(form_frame, bg="white")
        exam_frame.pack(fill='x', pady=(15, 10))
        
        midterm_frame = tk.Frame(exam_frame, bg="white")
        midterm_frame.pack(side='left', padx=10, expand=True, fill='x')
        tk.Label(midterm_frame, text="Giữa kỳ:", font=("Arial", 9, "bold"),
                bg="white").pack()
        self.midterm_entry = tk.Entry(midterm_frame, font=("Arial", 10), 
                                      width=10, justify='center')
        self.midterm_entry.pack()
        
        final_frame = tk.Frame(exam_frame, bg="white")
        final_frame.pack(side='left', padx=10, expand=True, fill='x')
        tk.Label(final_frame, text="Cuối kỳ:", font=("Arial", 9, "bold"),
                bg="white").pack()
        self.final_entry = tk.Entry(final_frame, font=("Arial", 10), 
                                    width=10, justify='center')
        self.final_entry.pack()
        
        # Average display
        avg_frame = tk.Frame(form_frame, bg="#ecf0f1", relief=tk.RIDGE, borderwidth=2)
        avg_frame.pack(fill='x', pady=(20, 15))
        
        tk.Label(avg_frame, text="📊 Trung bình môn:", font=("Arial", 10, "bold"),
                bg="#ecf0f1").pack(pady=(10, 5))
        
        self.avg_label = tk.Label(avg_frame, text="--",
                                 font=("Arial", 24, "bold"),
                                 bg="#ecf0f1", fg="#2c3e50")
        self.avg_label.pack(pady=(0, 10))
        
        # Calculate button
        calc_btn = tk.Button(form_frame, text="🧮 Tính trung bình",
                            command=self.calculate_average,
                            bg="#3498db", fg="white",
                            font=("Arial", 10, "bold"),
                            cursor="hand2", relief=tk.FLAT, padx=15, pady=8)
        calc_btn.pack(fill='x', pady=(0, 10))
        
        # Action buttons
        btn_frame = tk.Frame(form_frame, bg="white")
        btn_frame.pack(fill='x', pady=15)
        
        self.save_btn = tk.Button(btn_frame, text="💾 Lưu",
                                  command=self.save_grade,
                                  bg="#27ae60", fg="white",
                                  font=("Arial", 11, "bold"),
                                  cursor="hand2", relief=tk.FLAT, padx=20, pady=10)
        self.save_btn.pack(side='left', expand=True, fill='x', padx=(0, 5))
        
        self.clear_btn = tk.Button(btn_frame, text="🔄 Làm mới",
                                   command=self.clear_form,
                                   bg="#95a5a6", fg="white",
                                   font=("Arial", 11, "bold"),
                                   cursor="hand2", relief=tk.FLAT, padx=20, pady=10)
        self.clear_btn.pack(side='left', expand=True, fill='x', padx=(5, 0))
        
        # Note
        note_text = "💡 Tip: Để trống ô nào không có điểm"
        tk.Label(form_frame, text=note_text, font=("Arial", 9, "italic"),
                bg="white", fg="gray").pack(pady=(15, 0))
        
        self.current_grade_id = None
    
    def create_grades_table(self, parent):
        """Bảng điểm và thống kê"""
        # Title
        title_frame = tk.Frame(parent, bg="#e74c3c", height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="📊 Bảng điểm chi tiết", 
                font=("Arial", 16, "bold"),
                bg="#e74c3c", fg="white").pack(pady=15)
        
        # Filter
        filter_frame = tk.Frame(parent, bg="white", padx=20, pady=10)
        filter_frame.pack(fill='x')
        
        tk.Label(filter_frame, text="Xem:", font=("Arial", 10, "bold"),
                bg="white").pack(side='left', padx=(0, 10))
        
        self.view_year_var = tk.IntVar(value=self.current_year)
        year_spin = tk.Spinbox(filter_frame, from_=2020, to=2030,
                              textvariable=self.view_year_var, width=8,
                              font=("Arial", 10), command=self.load_grades)
        year_spin.pack(side='left', padx=(0, 15))
        
        self.view_semester_var = tk.IntVar(value=self.current_semester)
        tk.Radiobutton(filter_frame, text="HK1", variable=self.view_semester_var,
                      value=1, bg="white", font=("Arial", 10),
                      command=self.load_grades).pack(side='left', padx=5)
        tk.Radiobutton(filter_frame, text="HK2", variable=self.view_semester_var,
                      value=2, bg="white", font=("Arial", 10),
                      command=self.load_grades).pack(side='left', padx=5)
        
        # Refresh button
        tk.Button(filter_frame, text="🔄 Tải lại", command=self.load_grades,
                 bg="#3498db", fg="white", font=("Arial", 9, "bold"),
                 cursor="hand2", relief=tk.FLAT, padx=15, pady=5).pack(side='right')
        
        # Stats button
        tk.Button(filter_frame, text="📈 Thống kê", command=self.show_statistics,
                 bg="#9b59b6", fg="white", font=("Arial", 9, "bold"),
                 cursor="hand2", relief=tk.FLAT, padx=15, pady=5).pack(side='right', padx=(0, 10))
        
        # Table
        table_frame = tk.Frame(parent, bg="white", padx=20, pady=10)
        table_frame.pack(fill='both', expand=True)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient='vertical')
        v_scrollbar.pack(side='right', fill='y')
        
        h_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal')
        h_scrollbar.pack(side='bottom', fill='x')
        
        # Treeview
        columns = ("ID", "Môn", "TX1", "TX2", "TX3", "TX4", "GK", "CK", "TB")
        self.grades_tree = ttk.Treeview(table_frame, columns=columns, show='headings',
                                       yscrollcommand=v_scrollbar.set,
                                       xscrollcommand=h_scrollbar.set,
                                       height=15)
        
        v_scrollbar.config(command=self.grades_tree.yview)
        h_scrollbar.config(command=self.grades_tree.xview)
        
        # Headers
        headers = {
            "ID": ("ID", 50),
            "Môn": ("Môn học", 120),
            "TX1": ("TX1", 60),
            "TX2": ("TX2", 60),
            "TX3": ("TX3", 60),
            "TX4": ("TX4", 60),
            "GK": ("Giữa kỳ", 80),
            "CK": ("Cuối kỳ", 80),
            "TB": ("Trung bình", 90)
        }
        
        for col, (text, width) in headers.items():
            self.grades_tree.heading(col, text=text)
            self.grades_tree.column(col, width=width, anchor='center')
        
        self.grades_tree.pack(fill='both', expand=True)
        
        # Double click to edit
        self.grades_tree.bind('<Double-1>', self.edit_grade)
        
        # Context menu
        self.context_menu = tk.Menu(self.grades_tree, tearoff=0)
        self.context_menu.add_command(label="✏️ Sửa", command=self.edit_grade)
        self.context_menu.add_command(label="🗑️ Xóa", command=self.delete_grade)
        
        self.grades_tree.bind('<Button-3>', self.show_context_menu)
    
    def calculate_average(self):
        """Tính trung bình môn"""
        scores = []
        
        # TX scores
        for entry in self.tx_entries:
            val = entry.get().strip()
            if val:
                try:
                    score = float(val)
                    if 0 <= score <= 10:
                        scores.append(score)
                except:
                    pass
        
        # Midterm
        midterm = self.midterm_entry.get().strip()
        if midterm:
            try:
                score = float(midterm)
                if 0 <= score <= 10:
                    scores.append(score)
            except:
                pass
        
        # Final
        final = self.final_entry.get().strip()
        if final:
            try:
                score = float(final)
                if 0 <= score <= 10:
                    scores.append(score)
            except:
                pass
        
        if scores:
            avg = sum(scores) / len(scores)
            self.avg_label.config(text=f"{avg:.2f}")
            
            # Color based on score
            if avg >= 8:
                color = "#27ae60"  # Green
            elif avg >= 6.5:
                color = "#f39c12"  # Orange
            else:
                color = "#e74c3c"  # Red
            
            self.avg_label.config(fg=color)
        else:
            self.avg_label.config(text="--", fg="#2c3e50")
    
    def save_grade(self):
        """Lưu điểm"""
        subject = self.subject_var.get()
        year = self.year_var.get()
        semester = self.semester_var.get()
        
        # Parse scores
        def parse_score(entry):
            val = entry.get().strip()
            if not val:
                return None
            try:
                score = float(val)
                if 0 <= score <= 10:
                    return score
            except:
                pass
            return None
        
        tx1 = parse_score(self.tx_entries[0])
        tx2 = parse_score(self.tx_entries[1])
        tx3 = parse_score(self.tx_entries[2])
        tx4 = parse_score(self.tx_entries[3])
        midterm = parse_score(self.midterm_entry)
        final = parse_score(self.final_entry)
        
        # Calculate average
        scores = [s for s in [tx1, tx2, tx3, tx4, midterm, final] if s is not None]
        year_average = sum(scores) / len(scores) if scores else None
        
        # Create Grade object
        grade = Grade(
            id=self.current_grade_id,
            subject=subject,
            tx1=tx1, tx2=tx2, tx3=tx3, tx4=tx4,
            midterm=midterm,
            final=final,
            year_average=year_average,
            semester=semester,
            year=year,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        # Save or update
        if self.current_grade_id:
            # Update
            self.db.update_grade(
                self.current_grade_id,
                subject=subject,
                tx1=tx1, tx2=tx2, tx3=tx3, tx4=tx4,
                midterm=midterm, final=final,
                year_average=year_average,
                semester=semester, year=year
            )
            messagebox.showinfo("Thành công", "Đã cập nhật điểm!")
        else:
            # Add new
            self.db.add_grade(grade)
            messagebox.showinfo("Thành công", "Đã thêm điểm mới!")
        
        self.clear_form()
        self.load_grades()
    
    def clear_form(self):
        """Xóa form"""
        for entry in self.tx_entries:
            entry.delete(0, tk.END)
        self.midterm_entry.delete(0, tk.END)
        self.final_entry.delete(0, tk.END)
        self.avg_label.config(text="--", fg="#2c3e50")
        self.current_grade_id = None
        self.save_btn.config(text="💾 Lưu")
    
    def load_grades(self):
        """Load bảng điểm"""
        # Clear tree
        for item in self.grades_tree.get_children():
            self.grades_tree.delete(item)
        
        # Get year & semester
        year = self.view_year_var.get()
        semester = self.view_semester_var.get()
        
        # Load grades
        grades = self.db.get_all_grades(year=year, semester=semester)
        
        for grade in grades:
            def format_score(score):
                return f"{score:.1f}" if score is not None else "-"
            
            self.grades_tree.insert('', 'end', values=(
                grade.id,
                grade.subject,
                format_score(grade.tx1),
                format_score(grade.tx2),
                format_score(grade.tx3),
                format_score(grade.tx4),
                format_score(grade.midterm),
                format_score(grade.final),
                format_score(grade.year_average)
            ))
    
    def edit_grade(self, event=None):
        """Sửa điểm"""
        selected = self.grades_tree.selection()
        if not selected:
            return
        
        item = self.grades_tree.item(selected[0])
        grade_id = item['values'][0]
        
        grades = self.db.get_all_grades()
        grade = next((g for g in grades if g.id == grade_id), None)
        
        if not grade:
            return
        
        # Fill form
        self.subject_var.set(grade.subject)
        self.year_var.set(grade.year)
        self.semester_var.set(grade.semester)
        
        def fill_score(entry, score):
            entry.delete(0, tk.END)
            if score is not None:
                entry.insert(0, str(score))
        
        fill_score(self.tx_entries[0], grade.tx1)
        fill_score(self.tx_entries[1], grade.tx2)
        fill_score(self.tx_entries[2], grade.tx3)
        fill_score(self.tx_entries[3], grade.tx4)
        fill_score(self.midterm_entry, grade.midterm)
        fill_score(self.final_entry, grade.final)
        
        self.calculate_average()
        self.current_grade_id = grade_id
        self.save_btn.config(text="💾 Cập nhật")
    
    def show_context_menu(self, event):
        """Hiển thị context menu"""
        try:
            self.grades_tree.selection_set(self.grades_tree.identify_row(event.y))
            self.context_menu.post(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()
    
    def delete_grade(self):
        """Xóa điểm"""
        selected = self.grades_tree.selection()
        if not selected:
            return
        
        item = self.grades_tree.item(selected[0])
        grade_id = item['values'][0]
        subject = item['values'][1]
        
        if messagebox.askyesno("Xác nhận xóa", f"Xóa điểm môn {subject}?"):
            self.db.delete_grade(grade_id)
            self.load_grades()
            messagebox.showinfo("Thành công", "Đã xóa điểm!")
    
    def show_statistics(self):
        """Hiển thị thống kê"""
        year = self.view_year_var.get()
        semester = self.view_semester_var.get()
        
        grades = self.db.get_all_grades(year=year, semester=semester)
        
        if not grades:
            messagebox.showinfo("Thông báo", "Chưa có dữ liệu điểm!")
            return
        
        # Stats window
        stats_window = tk.Toplevel(self.frame)
        stats_window.title(f"📈 Thống kê - Năm {year} - HK{semester}")
        stats_window.geometry("600x700")
        stats_window.transient(self.frame)
        
        # Header
        header = tk.Frame(stats_window, bg="#9b59b6", height=60)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="📊 Phân tích thống kê",
                font=("Arial", 16, "bold"),
                bg="#9b59b6", fg="white").pack(pady=15)
        
        # Content
        content = tk.Frame(stats_window, bg="white", padx=30, pady=20)
        content.pack(fill='both', expand=True)
        
        # Calculate stats
        averages = [g.year_average for g in grades if g.year_average is not None]
        
        if not averages:
            tk.Label(content, text="Không đủ dữ liệu để thống kê",
                    font=("Arial", 12), bg="white").pack(pady=50)
            return
        
        overall_avg = sum(averages) / len(averages)
        highest = max(averages)
        lowest = min(averages)
        median = statistics.median(averages)
        
        # Find subjects
        best_subject = max(grades, key=lambda g: g.year_average if g.year_average else 0)
        worst_subject = min(grades, key=lambda g: g.year_average if g.year_average else 10)
        
        # Display stats
        stats_text = f"""
🎯 TỔNG QUAN

📊 Điểm trung bình chung: {overall_avg:.2f}
📈 Điểm cao nhất: {highest:.2f}
📉 Điểm thấp nhất: {lowest:.2f}
📍 Điểm trung vị: {median:.2f}

🏆 MÔN HỌC

✨ Môn giỏi nhất: {best_subject.subject} ({best_subject.year_average:.2f})
⚠️ Môn cần cải thiện: {worst_subject.subject} ({worst_subject.year_average:.2f})

📚 CHI TIẾT CÁC MÔN
"""
        
        tk.Label(content, text=stats_text, font=("Arial", 11),
                bg="white", justify='left').pack(anchor='w', pady=(0, 20))
        
        # Subject details
        detail_frame = tk.Frame(content, bg="#ecf0f1", relief=tk.RIDGE, borderwidth=2)
        detail_frame.pack(fill='both', expand=True)
        
        # Scrollable
        canvas = tk.Canvas(detail_frame, bg="#ecf0f1")
        scrollbar = ttk.Scrollbar(detail_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#ecf0f1")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Sort by average
        sorted_grades = sorted(grades, key=lambda g: g.year_average if g.year_average else 0, reverse=True)
        
        for i, grade in enumerate(sorted_grades):
            if grade.year_average is None:
                continue
            
            # Color coding
            if grade.year_average >= 8:
                color = "#27ae60"
                emoji = "🌟"
            elif grade.year_average >= 6.5:
                color = "#f39c12"
                emoji = "👍"
            else:
                color = "#e74c3c"
                emoji = "📚"
            
            subject_frame = tk.Frame(scrollable_frame, bg="#ecf0f1", pady=5)
            subject_frame.pack(fill='x', padx=10, pady=2)
            
            tk.Label(subject_frame, text=f"{i+1}. {emoji} {grade.subject}",
                    font=("Arial", 10, "bold"), bg="#ecf0f1",
                    width=20, anchor='w').pack(side='left')
            
            tk.Label(subject_frame, text=f"{grade.year_average:.2f}",
                    font=("Arial", 11, "bold"), bg="#ecf0f1",
                    fg=color, width=8).pack(side='left')
            
            # Progress bar
            bar_length = int(grade.year_average * 10)
            bar = "█" * bar_length + "░" * (100 - bar_length)
            tk.Label(subject_frame, text=bar[:20], font=("Arial", 8),
                    bg="#ecf0f1", fg=color).pack(side='left', padx=10)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Recommendations
        rec_frame = tk.Frame(content, bg="#fff3cd", relief=tk.RIDGE, borderwidth=2)
        rec_frame.pack(fill='x', pady=(20, 0))
        
        tk.Label(rec_frame, text="💡 GỢI Ý CẢI THIỆN",
                font=("Arial", 11, "bold"), bg="#fff3cd").pack(pady=(10, 5))
        
        recommendations = []
        if worst_subject.year_average < 6.5:
            recommendations.append(f"• Tập trung nhiều hơn vào môn {worst_subject.subject}")
        
        if overall_avg < 7:
            recommendations.append("• Nên dành thêm thời gian ôn tập mỗi ngày")
        
        improving_subjects = [g for g in grades if g.year_average and g.year_average < 8]
        if improving_subjects:
            recommendations.append(f"• Có {len(improving_subjects)} môn cần cải thiện thêm")
        
        if overall_avg >= 8:
            recommendations.append("• Xuất sắc! Hãy duy trì phong độ này! 🎉")
        
        rec_text = "\n".join(recommendations) if recommendations else "• Không có gợi ý đặc biệt"
        
        tk.Label(rec_frame, text=rec_text, font=("Arial", 10),
                bg="#fff3cd", justify='left').pack(anchor='w', padx=20, pady=(0, 10))
        
        # Close button
        tk.Button(content, text="Đóng", command=stats_window.destroy,
                 bg="#95a5a6", fg="white", font=("Arial", 10, "bold"),
                 cursor="hand2", relief=tk.FLAT, padx=30, pady=10).pack(pady=(20, 0))