from datetime import datetime
from time import sleep

from core import Task, DATE_FORMAT
from pytest import raises

def test_save_and_load_cycle():
    pass

def test_task_init():
    with raises(ValueError):
        Task(4, ' ')

    with raises(ValueError):
        Task(4, ' ', updated_at='Data totalmente realista')

    task = Task(4, 'Test 4 B)')
    date = datetime.now().strftime(DATE_FORMAT)
    assert (task.id, task.description, task.status, task.created_at, task.updated_at) == (4, 'Test 4 B)', 'todo', date, date)

def test_task_setters():
    task = Task(3, 'Test 3 :3')
    with raises(ValueError):
        task.description = '  '

    task.description = 'Test 3.1 :o'
    assert task.description == 'Test 3.1 :o'

def test_task_dates():
    task = Task(2, 'Test 2 :p')
    
    assert datetime.now().strftime(DATE_FORMAT) == task.created_at == task.updated_at

    sleep(1.5)
    task.update_time()

    assert datetime.now().strftime(DATE_FORMAT) == task.updated_at

def test_task_dict_full_cycle():
    task = Task(1, 'Test :)')
    dates = task.created_at, task.updated_at
    d = task.to_dict()

    assert d == {'id': 1, 'description': 'Test :)', 'status': 'todo', 'created_at': dates[0], 'updated_at': dates[1]}
    assert task == Task.from_dict(d)