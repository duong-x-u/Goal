import sqlite3
from datetime import datetime
from typing import List, Optional
from .models import Goal, Grade, UserStats

class DatabaseManager:
    def __init__(self, db_path: str = "dopamine.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Tạo các bảng nếu chưa tồn tại"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Bảng Goals
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                category TEXT,
                start_time TIMESTAMP,
                end_time TIMESTAMP,
                estimated_duration INTEGER,
                status TEXT DEFAULT 'in_progress',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                coins_earned INTEGER DEFAULT 0,
                ai_evaluation TEXT
            )
        ''')
        
        # Bảng Grades
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                tx1 REAL,
                tx2 REAL,
                tx3 REAL,
                tx4 REAL,
                midterm REAL,
                final REAL,
                year_average REAL,
                semester INTEGER,
                year INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Bảng UserStats
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_stats (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                total_coins INTEGER DEFAULT 0,
                current_level INTEGER DEFAULT 1,
                streak_days INTEGER DEFAULT 0,
                last_activity_date TIMESTAMP,
                total_goals_completed INTEGER DEFAULT 0
            )
        ''')
        
        # Tạo user stats mặc định nếu chưa có
        cursor.execute('SELECT COUNT(*) FROM user_stats')
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO user_stats (id, total_coins, current_level, streak_days, total_goals_completed)
                VALUES (1, 0, 1, 0, 0)
            ''')
        
        conn.commit()
        conn.close()
    
    # ==================== GOALS ====================
    
    def add_goal(self, goal: Goal) -> int:
        """Thêm mục tiêu mới"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO goals (title, description, category, start_time, end_time, 
                             estimated_duration, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (goal.title, goal.description, goal.category, goal.start_time,
              goal.end_time, goal.estimated_duration, goal.status, goal.created_at))
        
        goal_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return goal_id
    
    def get_all_goals(self, status: Optional[str] = None) -> List[Goal]:
        """Lấy tất cả mục tiêu"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if status:
            cursor.execute('SELECT * FROM goals WHERE status = ? ORDER BY created_at DESC', (status,))
        else:
            cursor.execute('SELECT * FROM goals ORDER BY created_at DESC')
        
        rows = cursor.fetchall()
        conn.close()
        
        goals = []
        for row in rows:
            goal = Goal(
                id=row[0], title=row[1], description=row[2], category=row[3],
                start_time=datetime.fromisoformat(row[4]) if row[4] else None,
                end_time=datetime.fromisoformat(row[5]) if row[5] else None,
                estimated_duration=row[6], status=row[7],
                created_at=datetime.fromisoformat(row[8]),
                completed_at=datetime.fromisoformat(row[9]) if row[9] else None,
                coins_earned=row[10], ai_evaluation=row[11] or ""
            )
            goals.append(goal)
        
        return goals
    
    def update_goal(self, goal_id: int, **kwargs):
        """Cập nhật mục tiêu"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        set_clause = ', '.join([f"{key} = ?" for key in kwargs.keys()])
        values = list(kwargs.values())
        values.append(goal_id)
        
        cursor.execute(f'UPDATE goals SET {set_clause} WHERE id = ?', values)
        conn.commit()
        conn.close()
    
    def complete_goal(self, goal_id: int, coins: int, ai_eval: str):
        """Đánh dấu hoàn thành mục tiêu"""
        self.update_goal(
            goal_id,
            status='completed',
            completed_at=datetime.now().isoformat(),
            coins_earned=coins,
            ai_evaluation=ai_eval
        )
        
        # Cập nhật user stats
        self.add_coins(coins)
        self.increment_goals_completed()
    
    def delete_goal(self, goal_id: int):
        """Xóa mục tiêu"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM goals WHERE id = ?', (goal_id,))
        conn.commit()
        conn.close()
    
    # ==================== GRADES ====================
    
    def add_grade(self, grade: Grade) -> int:
        """Thêm điểm mới"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO grades (subject, tx1, tx2, tx3, tx4, midterm, final, 
                              year_average, semester, year, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (grade.subject, grade.tx1, grade.tx2, grade.tx3, grade.tx4,
              grade.midterm, grade.final, grade.year_average, grade.semester,
              grade.year, grade.created_at, grade.updated_at))
        
        grade_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return grade_id
    
    def get_all_grades(self, year: Optional[int] = None, semester: Optional[int] = None) -> List[Grade]:
        """Lấy tất cả điểm"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = 'SELECT * FROM grades WHERE 1=1'
        params = []
        
        if year:
            query += ' AND year = ?'
            params.append(year)
        if semester:
            query += ' AND semester = ?'
            params.append(semester)
        
        query += ' ORDER BY subject'
        cursor.execute(query, params)
        
        rows = cursor.fetchall()
        conn.close()
        
        grades = []
        for row in rows:
            grade = Grade(
                id=row[0], subject=row[1], tx1=row[2], tx2=row[3], tx3=row[4],
                tx4=row[5], midterm=row[6], final=row[7], year_average=row[8],
                semester=row[9], year=row[10],
                created_at=datetime.fromisoformat(row[11]),
                updated_at=datetime.fromisoformat(row[12])
            )
            grades.append(grade)
        
        return grades
    
    def update_grade(self, grade_id: int, **kwargs):
        """Cập nhật điểm"""
        kwargs['updated_at'] = datetime.now().isoformat()
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        set_clause = ', '.join([f"{key} = ?" for key in kwargs.keys()])
        values = list(kwargs.values())
        values.append(grade_id)
        
        cursor.execute(f'UPDATE grades SET {set_clause} WHERE id = ?', values)
        conn.commit()
        conn.close()
    
    def delete_grade(self, grade_id: int):
        """Xóa điểm"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM grades WHERE id = ?', (grade_id,))
        conn.commit()
        conn.close()
    
    # ==================== USER STATS ====================
    
    def get_user_stats(self) -> UserStats:
        """Lấy thống kê user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user_stats WHERE id = 1')
        row = cursor.fetchone()
        conn.close()
        
        return UserStats(
            id=row[0], total_coins=row[1], current_level=row[2],
            streak_days=row[3],
            last_activity_date=datetime.fromisoformat(row[4]) if row[4] else None,
            total_goals_completed=row[5]
        )
    
    def add_coins(self, amount: int):
        """Thêm coins"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE user_stats 
            SET total_coins = total_coins + ?,
                current_level = (total_coins + ?) / 1000 + 1,
                last_activity_date = ?
            WHERE id = 1
        ''', (amount, amount, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    def increment_goals_completed(self):
        """Tăng số mục tiêu hoàn thành"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE user_stats 
            SET total_goals_completed = total_goals_completed + 1
            WHERE id = 1
        ''')
        conn.commit()
        conn.close()
    
    def update_streak(self, days: int):
        """Cập nhật streak"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE user_stats SET streak_days = ? WHERE id = 1', (days,))
        conn.commit()
        conn.close()