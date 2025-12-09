from datetime import datetime, timedelta
from typing import List, Callable
import threading
import time

class Notification:
    def __init__(self, goal_id: int, goal_title: str, notify_time: datetime):
        self.goal_id = goal_id
        self.goal_title = goal_title
        self.notify_time = notify_time
        self.is_sent = False

class NotificationManager:
    def __init__(self):
        self.notifications: List[Notification] = []
        self.callback: Callable = None
        self._running = False
        self._thread = None
    
    def add_notification(self, goal_id: int, goal_title: str, notify_time: datetime):
        """Thêm thông báo"""
        notif = Notification(goal_id, goal_title, notify_time)
        self.notifications.append(notif)
    
    def remove_notification(self, goal_id: int):
        """Xóa thông báo của goal"""
        self.notifications = [n for n in self.notifications if n.goal_id != goal_id]
    
    def start_monitoring(self, callback: Callable):
        """
        Bắt đầu monitor notifications
        callback(goal_id, goal_title) sẽ được gọi khi đến giờ
        """
        self.callback = callback
        self._running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
    
    def stop_monitoring(self):
        """Dừng monitoring"""
        self._running = False
    
    def _monitor_loop(self):
        """Loop kiểm tra notifications"""
        while self._running:
            now = datetime.now()
            
            for notif in self.notifications:
                if not notif.is_sent and now >= notif.notify_time:
                    if self.callback:
                        self.callback(notif.goal_id, notif.goal_title)
                    notif.is_sent = True
            
            # Xóa notifications đã gửi (quá 1 tiếng)
            self.notifications = [
                n for n in self.notifications 
                if not n.is_sent or (now - n.notify_time) < timedelta(hours=1)
            ]
            
            time.sleep(60)  # Check mỗi phút