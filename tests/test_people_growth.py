from datetime import date, datetime, timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.v1.endpoints.people_growth import (
    FeedbackCreate,
    InternalRoleCreate,
    ObjectiveCreate,
    create_internal_role,
    delete_internal_role,
    people_analytics,
    skill_job_matches,
)
from app.models.user import UserRole


@pytest.mark.asyncio
async def test_people_analytics_is_company_scoped_and_uses_explicit_signals():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as connection:
            await connection.execute(text(
                "CREATE TABLE users (id INTEGER PRIMARY KEY, company_id INTEGER, "
                "name TEXT, role TEXT, is_active BOOLEAN, date_of_joining DATE)"
            ))
            await connection.execute(text(
                "CREATE TABLE departments (id INTEGER PRIMARY KEY, company_id INTEGER, name TEXT)"
            ))
            await connection.execute(text(
                "CREATE TABLE employee_org (id INTEGER PRIMARY KEY, company_id INTEGER, "
                "user_id INTEGER, department_id INTEGER, is_active BOOLEAN, date_of_joining DATE)"
            ))
            await connection.execute(text(
                "CREATE TABLE attendance (id INTEGER PRIMARY KEY, company_id INTEGER, "
                "user_id INTEGER, punch_in DATETIME, overtime INTEGER)"
            ))
            await connection.execute(text(
                "CREATE TABLE performance_reviews (id INTEGER PRIMARY KEY, company_id INTEGER, "
                "employee_user_id INTEGER, rating NUMERIC, status TEXT)"
            ))
            await connection.execute(text(
                "INSERT INTO users VALUES "
                "(1, 7, 'Active One', 'employee', 1, date('now')), "
                "(2, 7, 'Inactive One', 'employee', 0, date('now')), "
                "(3, 8, 'Other Company', 'employee', 1, date('now'))"
            ))
            await connection.execute(text(
                "INSERT INTO departments VALUES (10, 7, 'Engineering'), (20, 8, 'Private')"
            ))
            await connection.execute(text(
                "INSERT INTO employee_org VALUES "
                "(1, 7, 1, 10, 1, date('now')), "
                "(2, 7, 2, 10, 0, date('now')), "
                "(3, 8, 3, 20, 1, date('now'))"
            ))
            recent = (datetime.utcnow() - timedelta(days=1)).isoformat(" ")
            await connection.execute(text(
                "INSERT INTO attendance VALUES "
                "(1, 7, 1, :recent, 1), (2, 7, 1, :recent, 1), "
                "(3, 7, 1, :recent, 1), (4, 7, 1, :recent, 1), "
                "(5, 7, 1, :recent, 1), (6, 7, 1, :recent, 1), "
                "(7, 7, 1, :recent, 1), (8, 7, 1, :recent, 1), "
                "(9, 8, 3, :recent, 1)"
            ), {"recent": recent})
            await connection.execute(text(
                "INSERT INTO performance_reviews VALUES (1, 7, 1, 4.5, 'published')"
            ))

        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            result = await people_analytics(
                session,
                SimpleNamespace(role=UserRole.hr_admin),
                SimpleNamespace(id=7),
            )

        assert result["active_headcount"] == 1
        assert result["new_hires_last_90_days"] == 1
        assert result["three_month_hiring_run_rate_projection"] == 2
        assert result["departments"] == [{
            "name": "Engineering",
            "headcount": 1,
            "inactive_records": 1,
            "repeated_overtime_workers": 1,
            "published_review_average": 4.5,
            "published_review_count": 1,
        }]
        assert any("separation dates" in note for note in result["data_notes"])
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_people_analytics_rejects_non_hr_roles():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with async_sessionmaker(engine)() as session:
            with pytest.raises(HTTPException) as error:
                await people_analytics(
                    session,
                    SimpleNamespace(role=UserRole.employee),
                    SimpleNamespace(id=7),
                )
        assert error.value.status_code == 403
    finally:
        await engine.dispose()


def test_objective_and_feedback_inputs_are_validated():
    objective = ObjectiveCreate(
        title="Improve onboarding",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 3, 31),
        key_results=[{"text": "Finish playbook", "progress": 25}],
    )
    assert objective.key_results[0].progress == 25
    assert FeedbackCreate(
        subject_user_id=4, feedback_type="360", message="Clear and actionable feedback."
    ).feedback_type == "360"


@pytest.mark.asyncio
async def test_custom_role_matches_required_skills_and_is_tenant_scoped():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as connection:
            await connection.execute(text(
                "CREATE TABLE employee_skills (id INTEGER PRIMARY KEY, company_id INTEGER, "
                "user_id INTEGER, name TEXT, proficiency INTEGER, interested_in_learning BOOLEAN, "
                "created_at DATETIME DEFAULT CURRENT_TIMESTAMP, updated_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
            ))
            await connection.execute(text(
                "CREATE TABLE internal_talent_roles (id INTEGER PRIMARY KEY, company_id INTEGER, "
                "created_by_id INTEGER, title TEXT, department TEXT, location TEXT, description TEXT, "
                "required_skills JSON NOT NULL, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
            ))
            await connection.execute(text(
                "CREATE TABLE job_openings (id INTEGER PRIMARY KEY, company_id INTEGER, slug TEXT, "
                "title TEXT, department TEXT, location TEXT, employment_type TEXT, openings INTEGER, "
                "salary_min NUMERIC, salary_max NUMERIC, description TEXT, requirements TEXT, status TEXT, "
                "created_by_id INTEGER, created_at DATETIME, updated_at DATETIME, auto_posted_at DATETIME, "
                "auto_post_results_json TEXT)"
            ))
            await connection.execute(text(
                "INSERT INTO employee_skills (id, company_id, user_id, name, proficiency, interested_in_learning) "
                "VALUES (1, 7, 11, 'React', 3, 0), (2, 8, 11, 'Python', 3, 0)"
            ))

        async with async_sessionmaker(engine, expire_on_commit=False)() as session:
            hr = SimpleNamespace(id=12, role=UserRole.hr_admin)
            employee = SimpleNamespace(id=11, role=UserRole.employee)
            company = SimpleNamespace(id=7)
            role = await create_internal_role(
                InternalRoleCreate(
                    title="Full stack developer",
                    required_skills=["React", "Python", " react "],
                ),
                session, hr, company,
            )
            result = await skill_job_matches(session, employee, company)
            assert len(result) == 1
            assert result[0]["match_percent"] == 50
            assert result[0]["matched_skills"] == ["React"]
            assert result[0]["skill_gap_suggestions"] == ["Python"]
            with pytest.raises(HTTPException) as error:
                await delete_internal_role(role["id"], session, hr, SimpleNamespace(id=8))
            assert error.value.status_code == 404
            with pytest.raises(HTTPException) as error:
                await create_internal_role(
                    InternalRoleCreate(title="Other", required_skills=["SQL"]),
                    session, employee, company,
                )
            assert error.value.status_code == 403
            await delete_internal_role(role["id"], session, hr, company)
            assert await skill_job_matches(session, employee, company) == []
    finally:
        await engine.dispose()
