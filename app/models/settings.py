# # app/models/settings.py
# from datetime import datetime
# from typing import Optional
# from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func, JSON
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import Mapped, mapped_column
# from app.db.base import Base
# from app.models.company import CompanyScopedMixin

# class EmployeeType(Base, CompanyScopedMixin):
#     __tablename__ = "employee_types"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(100), nullable=False)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

# class IDCardSetting(Base, CompanyScopedMixin):
#     __tablename__ = "id_card_settings"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    
#     # Numbering
#     auto_generate: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     prefix: Mapped[str] = mapped_column(String(10), default="EMP", nullable=False)
#     suffix: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
#     starting_number: Mapped[int] = mapped_column(default=1001, nullable=False)
    
#     # Template & Colors
#     template_id: Mapped[str] = mapped_column(String(50), default="classic", nullable=False)
#     primary_color: Mapped[str] = mapped_column(String(10), default="#E65F2B", nullable=False)
#     secondary_color: Mapped[str] = mapped_column(String(10), default="#FFC252", nullable=False)
#     text_color: Mapped[str] = mapped_column(String(10), default="#FFFFFF", nullable=False)
    
#     # Defaults
#     company_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
#     blood_group: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
#     updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

# class WorkShift(Base, CompanyScopedMixin):
#     __tablename__ = "work_shifts"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     shift_name: Mapped[str] = mapped_column(String(100), nullable=False)
#     description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
#     hours_type: Mapped[str] = mapped_column(String(20), default="Daily", nullable=False)
    
#     # Timings
#     full_day_in: Mapped[str] = mapped_column(String(10), default="09:00", nullable=False)
#     full_day_out: Mapped[str] = mapped_column(String(10), default="17:00", nullable=False)
#     full_day_duration: Mapped[str] = mapped_column(String(10), nullable=False) # e.g. "8"
    
#     half_day_in: Mapped[str] = mapped_column(String(10), default="09:00", nullable=False)
#     half_day_out: Mapped[str] = mapped_column(String(10), default="13:00", nullable=False)
#     half_day_duration: Mapped[str] = mapped_column(String(10), nullable=False) # e.g. "4"
    
#     # Settings
#     is_enable_switch_settings: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
#     custom_settings: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

# class HolidayPolicy(Base, CompanyScopedMixin):
#     __tablename__ = "holiday_policies"
#     __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

#     id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
#     policy_name: Mapped[str] = mapped_column(String(100), nullable=False)
#     description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
#     created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)





# app/models/settings.py
from datetime import datetime
from typing import Optional
from sqlalchemy import Boolean, DateTime, String, Text, func, JSON
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
from app.models.company import CompanyScopedMixin

class EmployeeType(Base, CompanyScopedMixin):
    __tablename__ = "employee_types"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

class IDCardSetting(Base, CompanyScopedMixin):
    __tablename__ = "id_card_settings"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    auto_generate: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    prefix: Mapped[str] = mapped_column(String(10), default="EMP", nullable=False)
    suffix: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    starting_number: Mapped[int] = mapped_column(default=1001, nullable=False)
    template_id: Mapped[str] = mapped_column(String(50), default="classic", nullable=False)
    primary_color: Mapped[str] = mapped_column(String(10), default="#E65F2B", nullable=False)
    secondary_color: Mapped[str] = mapped_column(String(10), default="#FFC252", nullable=False)
    text_color: Mapped[str] = mapped_column(String(10), default="#FFFFFF", nullable=False)
    company_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    blood_group: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

class WorkShift(Base, CompanyScopedMixin):
    __tablename__ = "work_shifts"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    shift_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    hours_type: Mapped[str] = mapped_column(String(20), default="Daily", nullable=False)
    full_day_in: Mapped[str] = mapped_column(String(10), default="09:00", nullable=False)
    full_day_out: Mapped[str] = mapped_column(String(10), default="17:00", nullable=False)
    full_day_duration: Mapped[str] = mapped_column(String(10), nullable=False)
    half_day_in: Mapped[str] = mapped_column(String(10), default="09:00", nullable=False)
    half_day_out: Mapped[str] = mapped_column(String(10), default="13:00", nullable=False)
    half_day_duration: Mapped[str] = mapped_column(String(10), nullable=False)
    is_enable_switch_settings: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    custom_settings: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

class HolidayPolicy(Base, CompanyScopedMixin):
    __tablename__ = "holiday_policies"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    policy_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

class WorkSchedulePolicy(Base, CompanyScopedMixin):
    __tablename__ = "work_schedule_policies"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"}

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    policy_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="Active", nullable=False)
    work_schedule: Mapped[dict] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)