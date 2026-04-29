"""
MiAssist — 多 Agent 企业智能工单自动化平台
Entry point
"""

import uvicorn
from api.server import app

if __name__ == "__main__":
    print("🚀 MiAssist 启动中...")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
