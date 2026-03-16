from __future__ import annotations
from datetime import datetime
from typing import Literal
import json

DATE_FORMAT = '%d/%m/%Y %H:%M:%S'
PATH = 'tasks.json'

class TaskNotFoundError(Exception):
    pass

class TaskTracker:
    def __init__(self) -> None:
        self.__json_handler = JsonHandler(PATH) 
        self.__tasks = self.__json_handler.load()
        self.__next_id = self.__tasks[-1].id + 1 if self.__tasks else 1

    def __id_search(self, id: int) -> Task:
        task = next((t for t in self.__tasks if t.id == id), None)

        if not task:
            raise TaskNotFoundError('Task not found.')
        
        return task

    def add(self, description: str) -> None:
        task = Task(self.__next_id, description)

        self.__tasks.append(task)
        self.__next_id += 1

        self.__json_handler.save(self.__tasks)

    def update(self, id: int, description: str) -> None:
        task = self.__id_search(id)

        task.description = description
        task.update_time()

        self.__json_handler.save(self.__tasks)

    def mark(self, id: int, status: Literal['done', 'todo', 'in-progress']) -> None:
        task = self.__id_search(id)

        task.status = status.lower()
        task.update_time()
        
        self.__json_handler.save(self.__tasks)

    def delete(self, id: int) -> None:
        task = self.__id_search(id)

        self.__tasks.remove(task)

        self.__json_handler.save(self.__tasks)

    def list(self, status: Literal['done', 'todo', 'in-progress'] | None = None) -> list[Task]:
        if status not in ('done', 'todo', 'in-progress'):
            return self.__tasks

        return [task for task in self.__tasks if task.status == status]

class JsonHandler:
    def __init__(self, file: str) -> None:
        self.__file = file

    def save(self, tasks: list[Task]) -> None:
        dicts = [t.to_dict() for t in tasks]
        with open(self.__file, mode='w', encoding='UTF-8') as file:
            json.dump(dicts, file, indent=4)
    
    def load(self) -> list[Task]:
        try:
            with open(self.__file, mode='r', encoding='UTF-8') as file:
                return sorted([Task.from_dict(t) for t in json.load(file)], key=lambda task: task.id)
        except FileNotFoundError:
            open(self.__file, 'w').close()
            return []

class Task:
    def __init__(self, id: int, description: str, created_at: str = None, updated_at: str = None, status: str = 'todo') -> None:
        self.__id = id
        self.__status = status

        x = datetime.now().strftime(DATE_FORMAT)

        if not created_at:
            created_at = x

        if not updated_at:
            updated_at = x

        self.__date_verification(created_at)
        self.__date_verification(updated_at)

        self.__created_at = created_at
        self.__updated_at = updated_at

        if not description.strip():
            raise ValueError('Invalid description.')
            
        self.__description = description

    @property
    def id(self) -> int:
        return self.__id
    
    @property
    def description(self) -> str:
        return self.__description

    @property
    def status(self) -> str:
        return self.__status

    @property
    def created_at(self) -> str:
        return self.__created_at

    @property
    def updated_at(self) -> str:
        return self.__updated_at
    
    @description.setter
    def description(self, description: str) -> None:
        if not description.strip():
            raise ValueError('Invalid description.')
        
        self.__description = description

    @status.setter
    def status(self, status: Literal['done', 'todo', 'in-progress']) -> None:
        if status not in ('done', 'todo', 'in-progress'):
            raise ValueError('Invalid status.')
        
        self.__status = status

    #Not really needed, but just to be sure
    def __date_verification(self, date: str) -> None:
        try:
            datetime.strptime(date, DATE_FORMAT)
        except ValueError:
            raise ValueError('Invalid date format.')

    @classmethod
    def from_dict(cls, dict: dict) -> Task:
        return cls(dict['id'], dict['description'], dict['created_at'], dict['updated_at'], dict['status'])
    
    def to_dict(self) -> dict:
        return {'id': self.__id, 'description': self.__description, 'status': self.__status, 'created_at': self.__created_at, 'updated_at': self.__updated_at}
    
    def update_time(self) -> None:
        self.__updated_at = datetime.now().strftime(DATE_FORMAT)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Task):
            return (self.id, self.description, self.status, self.created_at, self.updated_at) == (other.id, other.description, other.status, other.created_at, other.updated_at)
        
        raise NotImplementedError('Invalid operation.')

    def __repr__(self) -> str:
        return f'ID: {self.__id}\nDESCRIPTION: {self.__description}\nSTATUS: {self.__status}\nCREATED_AT: {self.__created_at}\nUPDATED_AT: {self.__updated_at}'
    
    def __str__(self) -> str:
        return f'Id: {self.__id} | Description: {self.__description} | STATUS: {self.__status}'