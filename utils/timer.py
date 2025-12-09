from datetime import datetime, timedelta
from typing import Callable, Optional
import threading

class Timer:
    def __init__(self):
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        self.is_running = False
        self._timer_thread: Optional[threading.Thread] = None
        self._callback: Optional[Callable] = None
    
    def start(self, callback: Optional[Callable] = None):
        """Bắt đầu đếm thời gian"""
        self.start_time = datetime.now()
        self.is_running = True
        self._callback = callback
        
        if callback:
            self._start_background_timer()
    
    def stop(self) -> timedelta:
        """Dừng đếm và trả về thời gian đã trôi qua"""
        if not self.is_running:
            return timedelta(0)
        
        self.end_time = datetime.now()
        self.is_running = False
        
        return self.get_elapsed()
    
    def get_elapsed(self) -> timedelta:
        """Lấy thời gian đã trôi qua"""
        if not self.start_time:
            return timedelta(0)
        
        end = self.end_time if self.end_time else datetime.now()
        return end - self.start_time
    
    def get_elapsed_string(self) -> str:
        """Lấy thời gian dạng string HH:MM:SS"""
        elapsed = self.get_elapsed()
        hours, remainder = divmod(int(elapsed.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def _start_background_timer(self):
        """Chạy timer background để update UI"""
        def update_loop():
            while self.is_running:
                if self._callback:
                    self._callback(self.get_elapsed_string())
                threading.Event().wait(1)  # Update mỗi giây
        
        self._timer_thread = threading.Thread(target=update_loop, daemon=True)
        self._timer_thread.start()
    
    def reset(self):
        """Reset timer"""
        self.start_time = None
        self.end_time = None
        self.is_running = False