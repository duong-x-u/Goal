from bytez import Bytez
from datetime import datetime, timedelta
from typing import Tuple

class AIEvaluator:
    def __init__(self, api_key: str = "bd48c79dbe719520bb9cc04e4fb226da"):
        self.sdk = Bytez(api_key)
        self.model = self.sdk.model("google/gemini-2.5-flash-lite")
    
    def evaluate_goal(self, title: str, description: str, category: str,
                     estimated_duration: int, actual_start: datetime, 
                     actual_end: datetime) -> Tuple[int, str]:
        """
        Đánh giá mục tiêu và trả về (coins, evaluation_text)
        
        Args:
            title: Tên mục tiêu
            description: Mô tả chi tiết
            category: Loại mục tiêu
            estimated_duration: Thời gian dự kiến (phút)
            actual_start: Thời gian bắt đầu thực tế
            actual_end: Thời gian kết thúc thực tế
        
        Returns:
            (coins, evaluation_text)
        """
        actual_duration = int((actual_end - actual_start).total_seconds() / 60)
        
        prompt = f"""
Bạn là một AI coach đánh giá mục tiêu học tập của học sinh.

**Thông tin mục tiêu:**
- Tên: {title}
- Mô tả: {description}
- Loại: {category}
- Thời gian dự kiến: {estimated_duration} phút
- Thời gian thực tế: {actual_duration} phút
- Ngày bắt đầu: {actual_start.strftime('%Y-%m-%d %H:%M')}
- Ngày kết thúc: {actual_end.strftime('%Y-%m-%d %H:%M')}

**Nhiệm vụ:**
1. Đánh giá chất lượng hoàn thành mục tiêu này
2. Tính toán số coins xứng đáng (từ 10-200 coins)
3. Đưa ra lời động viên và góp ý

**Tiêu chí đánh giá:**
- Độ khó của mục tiêu (dựa vào mô tả)
- Thời gian thực hiện (hoàn thành đúng hạn = bonus)
- Nếu thực tế > dự kiến quá nhiều → giảm coins (có thể làm việc không tập trung)
- Nếu thực tế < dự kiến nhiều → cũng review kỹ (có thể làm qua loa)
- Category quan trọng (học bài khó > làm việc nhà)

**Format trả về (BẮT BUỘC):**
COINS: [số coins từ 10-200]
EVALUATION: [2-3 câu đánh giá ngắn gọn, động viên]

Ví dụ:
COINS: 85
EVALUATION: Xuất sắc! Bạn đã hoàn thành đúng thời gian dự kiến. Việc học Toán 2 tiếng liên tục cho thấy sự tập trung cao. Tiếp tục phát huy nhé! 🌟
"""
        
        try:
            output, error = self.model.run([
                {
                    "role": "user",
                    "content": prompt
                }
            ])
            
            if error:
                print(f"AI Error: {error}")
                return self._fallback_evaluation(estimated_duration, actual_duration)
            
            # Parse output
            lines = output.strip().split('\n')
            coins = 50  # default
            evaluation = "Hoàn thành tốt! Tiếp tục cố gắng nhé!"
            
            for line in lines:
                if line.startswith('COINS:'):
                    try:
                        coins = int(line.replace('COINS:', '').strip())
                        coins = max(10, min(200, coins))  # Giới hạn 10-200
                    except:
                        pass
                elif line.startswith('EVALUATION:'):
                    evaluation = line.replace('EVALUATION:', '').strip()
            
            return coins, evaluation
            
        except Exception as e:
            print(f"Exception in AI evaluation: {e}")
            return self._fallback_evaluation(estimated_duration, actual_duration)
    
    def _fallback_evaluation(self, estimated: int, actual: int) -> Tuple[int, str]:
        """Đánh giá dự phòng khi AI lỗi"""
        ratio = actual / estimated if estimated > 0 else 1
        
        if ratio <= 1.1:  # Hoàn thành đúng hạn hoặc sớm hơn
            coins = 80
            eval_text = "Tuyệt vời! Bạn đã hoàn thành đúng thời gian dự kiến. Tiếp tục phát huy! 💪"
        elif ratio <= 1.5:  # Lâu hơn một chút
            coins = 60
            eval_text = "Tốt lắm! Mặc dù mất thời gian hơn dự kiến nhưng bạn đã hoàn thành. Keep going! 🌟"
        else:  # Lâu hơn nhiều
            coins = 40
            eval_text = "Đã hoàn thành! Lần sau thử chia nhỏ mục tiêu để dễ quản lý thời gian hơn nhé! 📚"
        
        return coins, eval_text