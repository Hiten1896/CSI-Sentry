import asyncio
import json
import math
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ROOM_OBJECTS = [
    {"name": "Main Door", "x": 100, "y": 100},
    {"name": "Smart TV", "x": 400, "y": 150},
    {"name": "My Desk", "x": 380, "y": 400}
]

def calculate_distance(p1, p2):
    return round(math.sqrt((p1['x'] - p2['x'])**2 + (p1['y'] - p2['y'])**2), 1)

def generate_skeleton_frame(tick):
    spine_x = 250 + 110 * math.sin(tick * 0.03)
    spine_y = 250 + 80 * math.cos(tick * 0.02)
    spine = {"x": spine_x, "y": spine_y}
    
    swing = math.sin(tick * 0.15) * 25
    
    frame = {
        "person": {
            "state": "Walking",
            "joints": {
                "head": {"x": spine_x, "y": spine_y - 60},
                "spine": spine,
                "left_hand": {"x": spine_x - 40, "y": spine_y + swing},
                "right_hand": {"x": spine_x + 40, "y": spine_y - swing},
                "left_foot": {"x": spine_x - 25, "y": spine_y + 90 + swing},
                "right_foot": {"x": spine_x + 25, "y": spine_y + 90 - swing}
            }
        },
        "room_objects": ROOM_OBJECTS,
        "proximity_alerts": []
    }
    
    for obj in ROOM_OBJECTS:
        dist = calculate_distance(spine, obj)
        status = "ALERT: CLOSE" if dist < 110 else "Safe"
        frame["proximity_alerts"].append({
            "object": obj["name"],
            "distance_cm": int(dist),
            "status": status
        })
        
    return frame

# NEW: This path serves your index.html file automatically on the server
@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.websocket("/ws/tracking")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    tick = 0
    try:
        while True:
            data_frame = generate_skeleton_frame(tick)
            await websocket.send_text(json.dumps(data_frame))
            tick += 1
            await asyncio.sleep(0.04)
    except Exception:
        pass