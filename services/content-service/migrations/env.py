"""Controlled owner migration entry point; never called by API startup."""
import os
import sys
from pathlib import Path
from alembic import context
from sqlalchemy import create_engine,pool
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'database-tools'))
from owned_migration import MigrationPolicy,migration_transaction
engine=create_engine(os.environ['CONTENT_MIGRATION_DATABASE_URL'],poolclass=pool.NullPool,hide_parameters=True)
with migration_transaction(engine,MigrationPolicy('content','content_migrator','content_runtime','content_operator')) as connection:
    context.configure(connection=connection,version_table_schema='content',version_table='alembic_version',include_schemas=True,include_name=lambda name,type_,parents:type_!='schema' or name=='content')
    with context.begin_transaction():context.run_migrations()
