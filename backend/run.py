import os
import uvicorn
from dotenv import load_dotenv

if __name__ == "__main__":
    load_dotenv()  # 读取 .env 文件
    port = int(os.getenv("APP_PORT", 8000))
    # 启动后端服务
    uvicorn.run("app.main:app", host="127.0.0.1", port=port, reload=True)