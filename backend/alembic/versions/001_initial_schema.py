"""Initial schema with seed data.

Revision ID: 001_initial
Revises:
Create Date: 2026-04-29

"""
import uuid
from datetime import date, datetime, timezone
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from passlib.context import CryptContext
from sqlalchemy.dialects import postgresql

revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

USER_ROLE = postgresql.ENUM(
    "ADMIN", "MANAGER", "DEVELOPER", "DESIGNER", name="user_role", create_type=False
)
PROJECT_STATUS = postgresql.ENUM(
    "PLANNING",
    "IN_PROGRESS",
    "COMPLETED",
    "ON_HOLD",
    name="project_status",
    create_type=False,
)
TASK_STATUS = postgresql.ENUM(
    "TO_DO", "IN_PROGRESS", "DONE", "BLOCKED", name="task_status", create_type=False
)
TASK_PRIORITY = postgresql.ENUM(
    "HIGH", "MEDIUM", "LOW", name="task_priority", create_type=False
)
PR_STATUS = postgresql.ENUM(
    "OPEN", "MERGED", "CLOSED", "DRAFT", name="pr_status", create_type=False
)
PERFORMANCE_TREND = postgresql.ENUM(
    "IMPROVING",
    "DECLINING",
    "STABLE",
    name="performance_trend",
    create_type=False,
)


def _create_enums(bind) -> None:
    USER_ROLE.create(bind, checkfirst=True)
    PROJECT_STATUS.create(bind, checkfirst=True)
    TASK_STATUS.create(bind, checkfirst=True)
    TASK_PRIORITY.create(bind, checkfirst=True)
    PR_STATUS.create(bind, checkfirst=True)
    PERFORMANCE_TREND.create(bind, checkfirst=True)


def _drop_enums(bind) -> None:
    PERFORMANCE_TREND.drop(bind, checkfirst=True)
    PR_STATUS.drop(bind, checkfirst=True)
    TASK_PRIORITY.drop(bind, checkfirst=True)
    TASK_STATUS.drop(bind, checkfirst=True)
    PROJECT_STATUS.drop(bind, checkfirst=True)
    USER_ROLE.drop(bind, checkfirst=True)


def upgrade() -> None:
    bind = op.get_bind()
    _create_enums(bind)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255)),
        sa.Column("role", USER_ROLE, nullable=False, server_default="DEVELOPER"),
        sa.Column("github_username", sa.String(255)),
        sa.Column("github_token", sa.String(1024)),
        sa.Column("avatar_url", sa.String(512)),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_github_username", "users", ["github_username"])

    op.create_table(
        "projects",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column(
            "manager_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("start_date", sa.Date),
        sa.Column("end_date", sa.Date),
        sa.Column("status", PROJECT_STATUS, nullable=False, server_default="PLANNING"),
        sa.Column("planned_completion", sa.Date),
        sa.Column("actual_completion", sa.Date),
        sa.Column("repository_url", sa.String(512)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )

    op.create_table(
        "tasks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column(
            "assigned_to",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("status", TASK_STATUS, nullable=False, server_default="TO_DO"),
        sa.Column("priority", TASK_PRIORITY, nullable=False, server_default="MEDIUM"),
        sa.Column("due_date", sa.Date),
        sa.Column("completed_date", sa.Date),
        sa.Column("estimated_hours", sa.Integer),
        sa.Column("actual_hours", sa.Integer),
        sa.Column(
            "created_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("is_deleted", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_tasks_project_status", "tasks", ["project_id", "status"])
    op.create_index("ix_tasks_assigned_status", "tasks", ["assigned_to", "status"])
    op.create_index("ix_tasks_due_date", "tasks", ["due_date"])

    op.create_table(
        "commits",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("commit_hash", sa.String(64), nullable=False, unique=True),
        sa.Column("message", sa.Text),
        sa.Column("branch_name", sa.String(255)),
        sa.Column("files_changed", sa.Integer, nullable=False, server_default="0"),
        sa.Column("additions", sa.Integer, nullable=False, server_default="0"),
        sa.Column("deletions", sa.Integer, nullable=False, server_default="0"),
        sa.Column("commit_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("synced_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_commits_user_date", "commits", ["user_id", "commit_date"])
    op.create_index("ix_commits_project_date", "commits", ["project_id", "commit_date"])

    op.create_table(
        "pull_requests",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("pr_number", sa.Integer, nullable=False),
        sa.Column("title", sa.String(512), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column("branch_from", sa.String(255)),
        sa.Column("branch_to", sa.String(255)),
        sa.Column("status", PR_STATUS, nullable=False, server_default="OPEN"),
        sa.Column("created_date", sa.DateTime(timezone=True)),
        sa.Column("merged_date", sa.DateTime(timezone=True)),
        sa.Column("additions", sa.Integer, nullable=False, server_default="0"),
        sa.Column("deletions", sa.Integer, nullable=False, server_default="0"),
        sa.Column("review_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("synced_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("project_id", "pr_number", name="uq_pr_project_number"),
    )
    op.create_index("ix_pr_user_status", "pull_requests", ["user_id", "status"])
    op.create_index("ix_pr_project_status", "pull_requests", ["project_id", "status"])

    op.create_table(
        "performance_scores",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("score_date", sa.Date, nullable=False),
        sa.Column("commits_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("lines_added", sa.Integer, nullable=False, server_default="0"),
        sa.Column("lines_deleted", sa.Integer, nullable=False, server_default="0"),
        sa.Column("productivity_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("tasks_completed", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tasks_on_time", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tasks_late", sa.Integer, nullable=False, server_default="0"),
        sa.Column("completion_efficiency", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("pr_reviews_given", sa.Integer, nullable=False, server_default="0"),
        sa.Column("helpful_comments", sa.Integer, nullable=False, server_default="0"),
        sa.Column("mentoring_sessions", sa.Integer, nullable=False, server_default="0"),
        sa.Column("collaboration_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("overall_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.UniqueConstraint(
            "user_id", "project_id", "score_date", name="uq_score_user_project_date"
        ),
    )
    op.create_index("ix_score_user_date", "performance_scores", ["user_id", "score_date"])
    op.create_index("ix_score_project_date", "performance_scores", ["project_id", "score_date"])

    op.create_table(
        "performance_trends",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("score_date", sa.Date, nullable=False),
        sa.Column("previous_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("current_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("change_points", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("trend", PERFORMANCE_TREND, nullable=False, server_default="STABLE"),
    )
    op.create_index("ix_trend_user_date", "performance_trends", ["user_id", "score_date"])

    op.create_table(
        "project_metrics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("metric_date", sa.Date, nullable=False),
        sa.Column("total_tasks", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tasks_to_do", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tasks_in_progress", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tasks_done", sa.Integer, nullable=False, server_default="0"),
        sa.Column("tasks_overdue", sa.Integer, nullable=False, server_default="0"),
        sa.Column("completion_percentage", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("on_time_percentage", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("total_commits", sa.Integer, nullable=False, server_default="0"),
        sa.Column("total_prs", sa.Integer, nullable=False, server_default="0"),
        sa.Column("merged_prs", sa.Integer, nullable=False, server_default="0"),
        sa.Column("branches_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("team_members_active", sa.Integer, nullable=False, server_default="0"),
        sa.Column("avg_productivity_score", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("planned_progress", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("actual_progress", sa.Numeric(5, 2), nullable=False, server_default="0"),
        sa.Column("planned_completion_date", sa.Date),
        sa.Column("days_remaining", sa.Integer, nullable=False, server_default="0"),
        sa.UniqueConstraint("project_id", "metric_date", name="uq_metrics_project_date"),
    )
    op.create_index(
        "ix_metrics_project_date", "project_metrics", ["project_id", "metric_date"]
    )

    _seed(op)


def downgrade() -> None:
    bind = op.get_bind()
    op.drop_index("ix_metrics_project_date", table_name="project_metrics")
    op.drop_table("project_metrics")
    op.drop_index("ix_trend_user_date", table_name="performance_trends")
    op.drop_table("performance_trends")
    op.drop_index("ix_score_project_date", table_name="performance_scores")
    op.drop_index("ix_score_user_date", table_name="performance_scores")
    op.drop_table("performance_scores")
    op.drop_index("ix_pr_project_status", table_name="pull_requests")
    op.drop_index("ix_pr_user_status", table_name="pull_requests")
    op.drop_table("pull_requests")
    op.drop_index("ix_commits_project_date", table_name="commits")
    op.drop_index("ix_commits_user_date", table_name="commits")
    op.drop_table("commits")
    op.drop_index("ix_tasks_due_date", table_name="tasks")
    op.drop_index("ix_tasks_assigned_status", table_name="tasks")
    op.drop_index("ix_tasks_project_status", table_name="tasks")
    op.drop_table("tasks")
    op.drop_table("projects")
    op.drop_index("ix_users_github_username", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
    _drop_enums(bind)


def _seed(op_instance) -> None:
    """Insert admin + sample project + sample team."""
    import os

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    admin_email = os.environ.get("SEED_ADMIN_EMAIL", "admin@worksphere.io")
    admin_password = os.environ.get("SEED_ADMIN_PASSWORD", "Admin@12345")
    admin_name = os.environ.get("SEED_ADMIN_NAME", "System Admin")

    now = datetime.now(timezone.utc)
    admin_id = uuid.uuid4()
    manager_id = uuid.uuid4()
    dev_id = uuid.uuid4()
    designer_id = uuid.uuid4()

    users = [
        (admin_id, admin_email, admin_name, pwd_context.hash(admin_password), "ADMIN"),
        (manager_id, "manager@worksphere.io", "Maya Manager", pwd_context.hash("Manager@123"), "MANAGER"),
        (dev_id, "dev@worksphere.io", "Devin Developer", pwd_context.hash("Developer@123"), "DEVELOPER"),
        (designer_id, "design@worksphere.io", "Dana Designer", pwd_context.hash("Designer@123"), "DESIGNER"),
    ]
    for uid, email, name, pwd, role in users:
        op_instance.execute(
            sa.text(
                """
                INSERT INTO users (id, email, full_name, hashed_password, role,
                                   is_active, created_at, updated_at)
                VALUES (:id, :email, :name, :pwd, :role, true, :now, :now)
                """
            ).bindparams(id=uid, email=email, name=name, pwd=pwd, role=role, now=now)
        )

    project_id = uuid.uuid4()
    op_instance.execute(
        sa.text(
            """
            INSERT INTO projects (id, name, description, manager_id, start_date, end_date,
                                  status, planned_completion, repository_url, created_at, updated_at)
            VALUES (:id, :name, :desc, :manager, :start, :end, :status, :planned, :repo, :now, :now)
            """
        ).bindparams(
            id=project_id,
            name="WorkSphere Pilot",
            desc="Sample project bootstrapped via Alembic seed",
            manager=manager_id,
            start=date.today(),
            end=date.today().replace(month=12, day=31),
            status="IN_PROGRESS",
            planned=date.today().replace(month=12, day=15),
            repo="https://github.com/worksphere/sample",
            now=now,
        )
    )

    sample_tasks = [
        ("Set up CI/CD pipeline", "TO_DO", "HIGH", dev_id),
        ("Design dashboard layouts", "IN_PROGRESS", "MEDIUM", designer_id),
        ("Implement metrics API", "DONE", "HIGH", dev_id),
        ("Document onboarding", "TO_DO", "LOW", manager_id),
    ]
    for title, status, priority, assignee in sample_tasks:
        op_instance.execute(
            sa.text(
                """
                INSERT INTO tasks (id, project_id, title, status, priority,
                                   assigned_to, created_by, created_at, updated_at)
                VALUES (:id, :pid, :title, :status, :priority, :assignee, :creator, :now, :now)
                """
            ).bindparams(
                id=uuid.uuid4(),
                pid=project_id,
                title=title,
                status=status,
                priority=priority,
                assignee=assignee,
                creator=admin_id,
                now=now,
            )
        )
