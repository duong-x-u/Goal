from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Goal:
    id: Optional[int]
    title: str
    description: str
    category: str
    start_time: datetime
    end_time: datetime
    estimated_duration: int  # phút
    status: str  # "in_progress", "completed", "cancelled"
    created_at: datetime
    completed_at: Optional[datetime]
    coins_earned: int = 0
    ai_evaluation: str = ""

@dataclass
class Grade:
    id: Optional[int]
    subject: str  # Toán, Văn, Anh...
    tx1: Optional[float]
    tx2: Optional[float]
    tx3: Optional[float]
    tx4: Optional[float]
    midterm: Optional[float]  # Giữa kỳ
    final: Optional[float]  # Cuối kỳ
    year_average: Optional[float]
    semester: int  # 1 or 2
    year: int
    created_at: datetime
    updated_at: datetime

@dataclass
class UserStats:
    id: Optional[int]
    total_coins: int
    current_level: int
    streak_days: int
    last_activity_date: Optional[datetime]
    total_goals_completed: int