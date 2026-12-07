"""Table descriptions (documentational; SQLite schema lives in database.py)."""

EXPERIMENTS_COLUMNS = (
    "simulation_id",
    "created_at",
    "prompt",
    "status",
    "physics_model",
    "solver",
    "parameters",
    "summary",
    "report",
)
