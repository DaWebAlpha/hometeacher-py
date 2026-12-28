import uvicorn
from server.src.app import app

PORT = 5301

if __name__ == "__main__":
    uvicorn.run(
        "server.src.app:app",
        host="127.0.0.1",
        port=PORT,
        reload=True
    )
