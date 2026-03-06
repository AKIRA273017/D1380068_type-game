import tkinter as tk
from tkinter import messagebox
import random
import time

# --- 資料格式 (對照 image_ea6406.png) ---
WORD_BANKS = {
    "Normal": ["apple", "banana", "cherry", "keyboard", "window", "happy"],
    "Hard": ["binary search", "linked list", "cloud storage", "artificial intelligence"],
    "Nightmare": [
        "Practice makes perfect.",
        "Accuracy is more important than speed.",
        "Consistency is the key to success."
    ]
}

# 難度設定 (對照 image_ea63e9.png)
DIFFICULTY_SETTINGS = {
    "Normal": {"time": 10},
    "Hard": {"time": 10},
    "Nightmare": {"time": 15}
}

# 顏色定義
BG_COLOR = "#2c3e50"
TEXT_COLOR = "white"
CORRECT_COLOR = "#2ecc71" # 綠色 (用作預設題目顏色)
ERROR_COLOR = "#e74c3c"   # 紅色

class TypingGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Speed Typing Challenge")
        self.root.geometry("600x550") # 稍微拉高一點視窗
        self.root.configure(bg=BG_COLOR)

        # 遊戲變數
        self.current_difficulty = tk.StringVar(value="Normal")
        self.total_rounds = tk.IntVar(value=5)
        self.current_round = 0
        self.score = 0
        self.time_left = 0
        self.is_playing = False
        self.target_text = ""
        self.timer_id = None # 用來存放 after 的計時器 ID

        self.setup_ui()

    def setup_ui(self):
        # 標題
        tk.Label(self.root, text="Speed Typing Challenge", font=("Arial", 24, "bold"), 
                 fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=20)

        # 回合數設定 (image_ea60a0.png)
        round_frame = tk.Frame(self.root, bg=BG_COLOR)
        round_frame.pack()
        tk.Label(round_frame, text="Rounds:", fg=TEXT_COLOR, bg=BG_COLOR, font=("Arial", 12)).pack(side=tk.LEFT)
        tk.Entry(round_frame, textvariable=self.total_rounds, width=5, font=("Arial", 12)).pack(side=tk.LEFT, padx=5)

        # 難度選擇
        diff_frame = tk.Frame(self.root, bg=BG_COLOR)
        diff_frame.pack(pady=10)
        for diff in ["Normal", "Hard", "Nightmare"]:
            tk.Radiobutton(diff_frame, text=diff, variable=self.current_difficulty, 
                           value=diff, indicatoron=0, width=12, font=("Arial", 10)).pack(side=tk.LEFT, padx=2)

        # 開始按鈕
        self.start_btn = tk.Button(self.root, text="Start Game", command=self.start_game,
                                   font=("Arial", 12, "bold"), width=15)
        self.start_btn.pack(pady=10)

        # === 題目顯示區 (這裡將實作正誤提示回饋) ===
        self.label_word = tk.Label(self.root, text="Ready?", font=("Consolas", 20, "bold"),
                                   fg=CORRECT_COLOR, bg=BG_COLOR) # 預設用綠色
        self.label_word.pack(pady=30, fill=tk.X) # fill X 讓閃爍範圍更大

        # === 剩餘時間 ===
        self.label_time = tk.Label(self.root, text="Time: --", font=("Arial", 12), fg=TEXT_COLOR, bg=BG_COLOR)
        self.label_time.pack()

        # === 輸入區 ===
        self.entry = tk.Entry(self.root, font=("Arial", 14), width=30, justify='center')
        self.entry.pack(pady=10)
        self.entry.bind("<Return>", self.check_answer)
        self.entry.config(state=tk.DISABLED)

        # === 成績顯示區 (image_ea6084.jpg) ===
        self.label_result = tk.Label(self.root, text="", font=("Arial", 14, "bold"), fg="#ecf0f1", bg=BG_COLOR)
        self.label_result.pack(pady=20)

    def start_game(self):
        # 驗證回合數
        if self.total_rounds.get() <= 0:
            messagebox.showwarning("Warning", "Rounds must be at least 1")
            return

        self.score = 0
        self.current_round = 0
        self.is_playing = True
        self.label_result.config(text="") # 清空上次成績
        self.start_btn.config(state=tk.DISABLED)
        self.entry.config(state=tk.NORMAL)
        self.next_question()

    def next_question(self):
        if self.current_round < self.total_rounds.get():
            self.current_round += 1
            diff = self.current_difficulty.get()
            self.target_text = random.choice(WORD_BANKS[diff])
            
            # 確保跳下一題時題目顏色恢復正常 (綠色)
            self.label_word.config(text=self.target_text, fg=CORRECT_COLOR)
            
            self.time_left = DIFFICULTY_SETTINGS[diff]["time"]
            self.entry.delete(0, tk.END)
            self.entry.focus()
            self.update_timer()
        else:
            self.end_game()

    def update_timer(self):
        # 停止舊的計時器防止重疊
        if self.timer_id:
            self.root.after_cancel(self.timer_id)

        if self.time_left > 0 and self.is_playing:
            self.label_time.config(text=f"Time: {self.time_left:.1f}s")
            self.time_left -= 0.1
            # Step 3 要求: 用 after 做倒數
            self.timer_id = self.root.after(100, self.update_timer)
        elif self.time_left <= 0 and self.is_playing:
            # 時間到: 強制判斷為錯誤 (紅燈閃爍)
            self.check_answer(is_timeout=True)

    def check_answer(self, event=None, is_timeout=False):
        # 停止計時器
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        if not self.is_playing: return

        # === [必做功能實作]: 正確/錯誤提示回饋 (image_ea63e1.png & image_ea6333.png) ===
        user_input = self.entry.get().strip()
        is_correct = (user_input == self.target_text) and not is_timeout
        
        # 準備回饋效果
        if is_correct:
            self.score += 1
            feedback_color = CORRECT_COLOR # 綠色
        else:
            feedback_color = ERROR_COLOR   # 紅色

        # 1. 執行閃爍回饋 (把題目區變色)
        self.label_word.config(fg=feedback_color)
        
        # 2. 鎖定輸入框避免閃爍時還能打字
        self.entry.config(state=tk.DISABLED)

        # 3. 延遲 0.2 秒後，自動切換到下一題 (或結束)
        self.root.after(200, self.finish_check)

    def finish_check(self):
        # 閃爍結束後的收尾工作
        if not self.is_playing: return # 避免多重觸發

        self.entry.config(state=tk.NORMAL) # 恢復輸入框
        
        if self.current_round < self.total_rounds.get():
            self.next_question()
        else:
            self.end_game()

    def end_game(self):
        self.is_playing = False
        if self.timer_id: self.root.after_cancel(self.timer_id) # 確保結束時取消所有計時

        self.label_word.config(text="Game Over", fg=TEXT_COLOR)
        self.entry.config(state=tk.DISABLED)
        self.start_btn.config(state=tk.NORMAL)
        
        # 最後的成績結算畫面 (image_ea6084.jpg)
        accuracy = (self.score / self.total_rounds.get()) * 100
        result_text = f"Final Score: {self.score}/{self.total_rounds.get()} ({accuracy:.0f}%)"
        self.label_result.config(text=result_text, fg=CORRECT_COLOR)

if __name__ == "__main__":
    root = tk.Tk()
    game = TypingGame(root)
    root.mainloop()