"""Alembic environment for a verified KDG worker's existing owner transaction."""
from alembic import context


connection = context.config.attributes.get('connection')
if context.is_offline_mode() or connection is None or not connection.in_transaction():
    raise RuntimeError('kdg_first_tables_owned_transaction_required')

context.configure(connection=connection, version_table_schema='kdg_capture',
                  version_table='alembic_version', transactional_ddl=True)
options = context.get_context().opts
if (getattr(options.get('fn'), '__name__', None) != 'upgrade'
        or options.get('destination_rev') != '0003_kdg_provision_eligibility'):
    raise RuntimeError('kdg_first_tables_upgrade_only')
with context.begin_transaction():
    context.run_migrations()
