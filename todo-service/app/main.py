"""Точка входа ToDo-сервиса."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Response, status

from app.config import DATABASE_PATH
from app.database import TaskRepository
from app.schemas import Task, TaskCreate, TaskUpdate


repository = TaskRepository(DATABASE_PATH)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    repository.initialize()
    yield


app = FastAPI(title="ToDo Service", version="1.0.0", lifespan=lifespan)


def get_task_or_404(task_id: int) -> dict[str, Any]:
    task = repository.get(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача {task_id} не найдена",
        )
    return task


@app.get("/health", tags=["service"])
def healthcheck() -> dict[str, str]:
    """Проверить доступность сервиса."""
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(task_data: TaskCreate) -> dict[str, Any]:
    return repository.create(task_data.title, task_data.description)


@app.get("/tasks", response_model=list[Task], tags=["tasks"])
def list_tasks() -> list[dict[str, Any]]:
    return repository.list()


@app.get("/tasks/{task_id}", response_model=Task, tags=["tasks"])
def get_task(task_id: int) -> dict[str, Any]:
    return get_task_or_404(task_id)


@app.patch("/tasks/{task_id}", response_model=Task, tags=["tasks"])
def update_task(task_id: int, task_data: TaskUpdate) -> dict[str, Any]:
    task = repository.update(task_id, **task_data.model_dump(exclude_unset=True))
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача {task_id} не найдена",
        )
    return task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["tasks"],
)
def delete_task(task_id: int) -> Response:
    if not repository.delete(task_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Задача {task_id} не найдена",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
