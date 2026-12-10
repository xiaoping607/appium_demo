import logging
import os
from datetime import datetime

def get_logger(name=__name__):
    # 1. 创建一个名为 'appium_test' 的 logger
    logger = logging.getLogger('appium_test')
    logger.setLevel(logging.INFO) # 设置最低记录级别
    
    # 如果已经有处理器了，直接返回，防止重复添加
    if logger.handlers:
        return logger
        
    # 2. 设置日志文件保存的目录（自动创建 logs 文件夹）
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        
    # 日志文件名以日期命名（比如 logs/2026-12-09.log）
    log_file = os.path.join(log_dir, f"{datetime.now().strftime('%Y-%m-%d')}.log")
    
    # 3. 设置输出格式： 时间 - 级别 - 文件名 - 行号 - 信息
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s')
    
    # 4. 文件处理器（把日志写进文件）
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(formatter)
    
    # 5. 终端处理器（保留你习惯的终端打印功能）
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # 把它们都加到 logger 里
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# 实例化一个全局 logger，方便全局调用
log = get_logger()