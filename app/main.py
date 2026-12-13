"""FastAPI entrypoint for the Mini Ticket Tracker."""
from contextlib import asynccontextmanager
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, status

from app import db
from app.schemas import TicketCreate, TicketOut, TicketUpdate

load_dotenv()
DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", "tickets.db"))


def create_app(db_path: Path | None = None) -> FastAPI:
    resolved_db = db_path or DEFAULT_DB_PATH
    if db_path is not None:
        db.init_db(resolved_db)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        db.init_db(resolved_db)
        yield

    application = FastAPI(title="Mini Ticket Tracker API", version="1.0.0",
                          lifespan=lifespan)
    application.state.db_path = resolved_db

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/tickets", response_model=list[TicketOut])
    def get_tickets(priority: str | None = None, ticket_status: str | None = None):
        # Query parameter is named ticket_status to avoid confusion with HTTP status.
        return db.list_tickets(application.state.db_path, priority, ticket_status)

    @application.post("/tickets", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
    def post_ticket(payload: TicketCreate):
        if not payload.title.strip():
            raise HTTPException(status_code=422, detail="Title cannot be blank whitespace.")
        return db.create_ticket(application.state.db_path, payload.title,
                                 payload.description, payload.priority)

    @application.patch("/tickets/{ticket_id}", response_model=TicketOut)
    def patch_ticket(ticket_id: int, payload: TicketUpdate):
        updated = db.update_ticket(application.state.db_path, ticket_id,
                                   payload.status, payload.priority)
        if updated is None:
            raise HTTPException(status_code=404, detail="Ticket not found")
        return updated

    @application.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
    def remove_ticket(ticket_id: int):
        if not db.delete_ticket(application.state.db_path, ticket_id):
            raise HTTPException(status_code=404, detail="Ticket not found")

    return application


app = create_app()
