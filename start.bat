@echo off
:: 啟動虛擬環境
call .venv\Scripts\activate
:: 執行遊戲
python main.py
:: 保持視窗開啟方便查看錯誤
pause