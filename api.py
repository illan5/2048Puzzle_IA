# api.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from uuid import uuid4

from game import Game, Direction

app = FastAPI()
games = {}

class CreateGameRequest(BaseModel):
    size: int = 4
    win_target: int = 2048
    hint_provider: str = "heuristic"

class MoveRequest(BaseModel):
    direction: str

@app.post("/games")
def create_game(request: CreateGameRequest):
    """Create a new game."""
    game = Game(size=request.size, win_target=request.win_target, hint_provider=request.hint_provider)
    game.start()
    game_id = str(uuid4())
    games[game_id] = game
    return {"game_id": game_id, "game": game}

@app.get("/games/{game_id}")
def get_game(game_id: str):
    game = games.get(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return game.to_dict()

@app.post("/games/{game_id}/moves")
def move(game_id: str, req: MoveRequest):
    game = games.get(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    try:
        direction = Direction(req.direction)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid direction")

    changed =  game.move(direction)
    return {"changed": changed, "state": game.to_dict()}

@app.get("/games/{game_id}/hint")
def hint(game_id: str):
    game = games.get(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    suggestion = game.get_ai_suggestion()
    return {"suggestion": suggestion.value if suggestion else None}
