import os
from dotenv import load_dotenv

from psycopg_pool import AsyncConnectionPool
from psycopg.rows import dict_row
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver


load_dotenv()
DB_URI = os.environ.get("DATABASE_URL")


def get_db_pool():
    return AsyncConnectionPool(
        conninfo=DB_URI,
        max_size=10,
        open=False,
        kwargs={"autocommit": True, "row_factory": dict_row},
    )


async def setup_checkpointer(pool: AsyncConnectionPool):
    checkpointer = AsyncPostgresSaver(pool)
    await checkpointer.setup()  # Auto create tables in postgresql
    return checkpointer
