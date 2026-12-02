
"""
JobConnect - Alembic Database Migration Environment

Purpose:
    This file configures Alembic to manage database schema
    migrations for the JobConnect application.

Responsibilities:
    1. Connect Alembic with the SQLAlchemy Base metadata.
    2. Reuse the existing SQLAlchemy database engine.
    3. Configure offline database migrations.
    4. Configure online database migrations.
    5. Detect changes in SQLAlchemy models for
       automatic migration generation.

Database Configuration:
    Database credentials are loaded from the root .env file
    through app.core.config and app.db.session.

    No database credentials are stored in this file.
"""


# =========================================================
# 1. IMPORT REQUIRED MODULES
# =========================================================

# fileConfig:
# Reads the logging configuration from alembic.ini.
# This allows Alembic to display migration messages
# according to the configured logging levels and format.
from logging.config import fileConfig


# context:
# Provides Alembic's migration environment API.
# It allows us to configure and execute database migrations.
from alembic import context


# Base:
# Imports the SQLAlchemy Declarative Base class.
# All SQLAlchemy models in JobConnect will inherit from Base.
#
# Base.metadata stores the table definitions, columns,
# constraints, indexes, and relationships registered
# by the SQLAlchemy models.
from app.db.base import Base


# engine:
# Imports the existing SQLAlchemy database engine.
# This engine is configured in app.db.session.
#
# It uses PostgreSQL connection settings loaded from
# the root .env file through the application settings.
from app.db.session import engine


import app.modules.auth.models
import app.modules.candidates.models
import app.modules.companies.models
import app.modules.jobs.models
import app.modules.applications.models
import app.modules.interviews.models
import app.modules.notifications.models
import app.modules.reviews.models
import app.modules.audit_logs.models

# =========================================================
# 2. ALEMBIC CONFIGURATION
# =========================================================

# context.config returns the Alembic Config object.
#
# This object provides access to configuration settings
# defined in alembic.ini and controls the migration process.
config = context.config


# Configure Alembic logging.
#
# fileConfig() reads the logging configuration from
# alembic.ini and initializes the configured loggers.
#
# The condition checks whether a configuration file
# is available before attempting to load it.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# =========================================================
# 3. SQLALCHEMY MODEL METADATA
# =========================================================

# target_metadata tells Alembic where to find the
# SQLAlchemy model definitions.
#
# Base.metadata contains the database schema information
# registered by all imported SQLAlchemy models.
#
# Alembic uses this metadata during autogeneration to
# compare the application models with the actual
# PostgreSQL database schema.
#
# IMPORTANT:
# All model modules must be imported before autogeneration
# so that their tables are registered in Base.metadata.
target_metadata = Base.metadata


# =========================================================
# 4. OFFLINE MIGRATION CONFIGURATION
# =========================================================

def run_migrations_offline() -> None:
    """
    Configure and execute database migrations in offline mode.

    Offline mode:
        - Does not establish a live database connection.
        - Uses the configured SQLAlchemy database URL.
        - Generates SQL statements for migration scripts.
        - Is useful when SQL needs to be generated and
          reviewed separately before execution.
    """

    # Retrieve the database URL from the existing engine.
    #
    # hide_password=True ensures that the password is not
    # included in the rendered URL.
    #
    # The database URL contains the PostgreSQL dialect,
    # host, port, and database name.
    url = engine.url.render_as_string(hide_password=True)


    # Configure Alembic's migration context for offline mode.
    context.configure(

        # Database URL used to identify the target database.
        url=url,

        # SQLAlchemy metadata used for migration autogeneration.
        target_metadata=target_metadata,

        # Render parameter values directly into generated SQL.
        # This is required for offline SQL script generation.
        literal_binds=True,

        # Use named parameter formatting for generated SQL.
        dialect_opts={"paramstyle": "named"},

        # Detect changes in column data types when comparing
        # SQLAlchemy models with the existing database schema.
        compare_type=True,
    )


    # Begin a migration transaction.
    #
    # This provides the transaction context in which
    # Alembic executes its migration operations.
    with context.begin_transaction():

        # Execute the migration operations.
        context.run_migrations()


# =========================================================
# 5. ONLINE MIGRATION CONFIGURATION
# =========================================================


def run_migrations_online() -> None:
    """
    Configure and execute database migrations in online mode.

    Supports two connection strategies:

        1. Use an externally supplied connection when provided.
        2. Otherwise, use the application's configured engine.

    This allows automated tests to run migrations against
    a dedicated test database without touching development data.
    """

    # -----------------------------------------------------
    # 1. Check for an externally supplied connection
    # -----------------------------------------------------

    connection = config.attributes.get("connection")

    if connection is not None:

        # Use the externally supplied connection.
        # The caller is responsible for managing its lifecycle.

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()

        return

    # -----------------------------------------------------
    # 2. Default application database connection
    # -----------------------------------------------------

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()



# =========================================================
# 6. SELECT MIGRATION EXECUTION MODE
# =========================================================

# context.is_offline_mode() determines which migration
# execution mode Alembic should use.
#
# Offline mode:
#     Generates SQL without establishing a live connection.
#
# Online mode:
#     Connects to PostgreSQL and executes migrations.
#
# This conditional ensures that the appropriate migration
# function is called based on the Alembic command.

if context.is_offline_mode():

    # Execute migrations in offline mode.
    run_migrations_offline()

else:

    # Execute migrations in online mode.
    run_migrations_online()
