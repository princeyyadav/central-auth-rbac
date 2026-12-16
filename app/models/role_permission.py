from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String, DateTime, func, ForeignKey
from app.core.db import Base
from datetime import datetime
import uuid

class RolePermission(Base):

    __tablename__ = "role_permissions"

    role_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)

    permission_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    