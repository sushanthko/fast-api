from sqlalchemy import create_engine
from sqlmodel import SQLModel

from .constants import SQLITE_URL
from .utils import is_debug_mode

connect_args = {'check_same_thread': False}
engine = create_engine(SQLITE_URL, echo='debug' if is_debug_mode() else False, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
