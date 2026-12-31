from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import inspect, text
from collections.abc import AsyncGenerator
from dotenv import load_dotenv
import os

load_dotenv()

class Base(DeclarativeBase):
    pass


DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL and DATABASE_URL.startswith("postgresql+asyncpg://"):
    DATABASE_URL = DATABASE_URL.replace("sslmode=", "ssl=", 1)
print("DATABASE_URL =", DATABASE_URL)
engine = create_async_engine(DATABASE_URL)
database_session = async_sessionmaker(engine, expire_on_commit=False)

async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        for table_name in ("expenses", "sanctioned_amounts"):
            columns = await conn.run_sync(
                lambda sync_conn: {
                    column["name"] for column in inspect(sync_conn).get_columns(table_name)
                }
            )
            if table_name == "sanctioned_amounts" and "sanction_date" not in columns:
                await conn.execute(text("ALTER TABLE sanctioned_amounts ADD COLUMN sanction_date DATE"))
            if "project_id" not in columns:
                column_type = Base.metadata.tables[table_name].c.project_id.type.compile(
                    dialect=conn.dialect
                )
                await conn.execute(
                    text(f"ALTER TABLE {table_name} ADD COLUMN project_id {column_type}")
                )

    from sqlalchemy import select, update
    from app.models import Expense, Project, SanctionedAmount

    async with database_session() as session:
        result = await session.execute(
            select(Project).where(Project.name == "House Construction")
        )
        default_project = result.scalars().first()
        if default_project is None:
            default_project = Project(name="House Construction")
            session.add(default_project)
            await session.flush()

        await session.execute(
            update(Expense)
            .where(Expense.project_id.is_(None))
            .values(project_id=default_project.id)
        )
        await session.execute(
            update(SanctionedAmount)
            .where(SanctionedAmount.project_id.is_(None))
            .values(project_id=default_project.id)
        )
        await session.commit()

async def get_async_session() -> AsyncGenerator[async_sessionmaker, None]:
    async with database_session() as session:
        yield session