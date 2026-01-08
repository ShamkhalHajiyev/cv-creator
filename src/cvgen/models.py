"""Pydantic models for resume data validation."""

from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


class Bullet(BaseModel):
    """A bullet point with optional sub-bullets and tags."""

    text: str = Field(..., min_length=1, description="The bullet point text")
    sub_bullets: list[str] = Field(default_factory=list, description="Optional sub-bullet points")
    tags: list[str] = Field(default_factory=list, description="Tags for filtering (e.g., ml, leadership)")
    enabled: bool = Field(default=True, description="Whether this bullet is included")


class ExperienceEntry(BaseModel):
    """A single work experience entry."""

    id: str = Field(..., min_length=1, description="Unique identifier for merging")
    company: str = Field(..., min_length=1, description="Company name")
    location: str = Field(default="", description="Location (e.g., San Francisco, CA)")
    title: str = Field(..., min_length=1, description="Job title")
    start_date: str = Field(..., description="Start date (MM/YYYY format)")
    end_date: str = Field(..., description="End date (MM/YYYY or 'Present')")
    bullets: list[Bullet] = Field(default_factory=list, description="Achievement bullet points")
    tags: list[str] = Field(default_factory=list, description="Tags for filtering")
    enabled: bool = Field(default=True, description="Whether this entry is included")
    priority: int = Field(default=3, ge=1, le=5, description="Priority for ordering (1=highest)")

    @field_validator("start_date", "end_date")
    @classmethod
    def validate_date_format(cls, v: str) -> str:
        """Validate date is in MM/YYYY format or 'Present'."""
        if v.lower() == "present":
            return "Present"
        if not re.match(r"^(0[1-9]|1[0-2])/\d{4}$", v):
            raise ValueError(f"Date must be in MM/YYYY format or 'Present', got '{v}'")
        return v


class Education(BaseModel):
    """An education entry."""

    id: str = Field(..., min_length=1, description="Unique identifier for merging")
    institution: str = Field(..., min_length=1, description="School/University name")
    degree: str = Field(..., min_length=1, description="Degree type (e.g., Bachelor's, Master's)")
    field: str = Field(..., min_length=1, description="Field of study")
    location: str = Field(default="", description="Location")
    start_date: str = Field(default="", description="Start date (MM/YYYY)")
    end_date: str = Field(..., description="End date (MM/YYYY or expected)")
    gpa: str | None = Field(default=None, description="GPA (optional)")
    honors: list[str] = Field(default_factory=list, description="Honors and awards")
    enabled: bool = Field(default=True, description="Whether this entry is included")
    priority: int = Field(default=3, ge=1, le=5, description="Priority for ordering")


class Skill(BaseModel):
    """A single skill with level and tags."""

    name: str = Field(..., min_length=1, description="Skill name")
    level: int = Field(default=3, ge=1, le=5, description="Proficiency level (1-5)")
    tags: list[str] = Field(default_factory=list, description="Tags for filtering")
    enabled: bool = Field(default=True, description="Whether this skill is included")


class SkillGroup(BaseModel):
    """A group of related skills."""

    category: str = Field(..., min_length=1, description="Category name (e.g., Programming)")
    skills: list[Skill] = Field(default_factory=list, description="Skills in this category")
    enabled: bool = Field(default=True, description="Whether this group is included")
    priority: int = Field(default=3, ge=1, le=5, description="Priority for ordering")


class Certificate(BaseModel):
    """A professional certificate."""

    id: str = Field(..., min_length=1, description="Unique identifier")
    name: str = Field(..., min_length=1, description="Certificate name")
    issuer: str = Field(..., min_length=1, description="Issuing organization")
    date: str = Field(default="", description="Date obtained (MM/YYYY)")
    url: str | None = Field(default=None, description="Credential URL")
    enabled: bool = Field(default=True, description="Whether this is included")


class Language(BaseModel):
    """A language proficiency entry."""

    name: str = Field(..., min_length=1, description="Language name")
    level: str = Field(..., min_length=1, description="Proficiency level (Native, Fluent, etc.)")
    enabled: bool = Field(default=True, description="Whether this is included")


class Project(BaseModel):
    """A project entry."""

    id: str = Field(..., min_length=1, description="Unique identifier")
    name: str = Field(..., min_length=1, description="Project name")
    description: str = Field(..., min_length=1, description="Brief description")
    url: str | None = Field(default=None, description="Project URL")
    technologies: list[str] = Field(default_factory=list, description="Technologies used")
    bullets: list[Bullet] = Field(default_factory=list, description="Achievement bullets")
    tags: list[str] = Field(default_factory=list, description="Tags for filtering")
    enabled: bool = Field(default=True, description="Whether this is included")
    priority: int = Field(default=3, ge=1, le=5, description="Priority for ordering")


class ContactInfo(BaseModel):
    """Contact information section."""

    name: str = Field(..., min_length=1, description="Full name")
    title: str = Field(..., min_length=1, description="Professional title")
    email: str = Field(..., description="Email address")
    phone: str = Field(default="", description="Phone number")
    location: str = Field(default="", description="Location (City, State/Country)")
    linkedin: str = Field(default="", description="LinkedIn profile URL or username")
    github: str = Field(default="", description="GitHub profile URL or username")
    website: str = Field(default="", description="Personal website URL")
    photo: str | None = Field(default=None, description="Path to headshot photo")

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Basic email validation."""
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError(f"Invalid email format: '{v}'")
        return v


class Resume(BaseModel):
    """Complete resume data model."""

    contact: ContactInfo = Field(..., description="Contact information")
    summary: str = Field(default="", description="Professional summary")
    summary_in_sidebar: bool = Field(
        default=False, description="If true, show summary in sidebar; else in main column"
    )
    skills: list[SkillGroup] = Field(default_factory=list, description="Skill categories")
    experience: list[ExperienceEntry] = Field(default_factory=list, description="Work experience")
    education: list[Education] = Field(default_factory=list, description="Education history")
    projects: list[Project] = Field(default_factory=list, description="Notable projects")
    certificates: list[Certificate] = Field(default_factory=list, description="Certifications")
    languages: list[Language] = Field(default_factory=list, description="Language proficiencies")
    hobbies: list[str] = Field(default_factory=list, description="Hobbies/Interests")
    sections_order: list[str] = Field(
        default_factory=lambda: ["summary", "experience", "education", "projects"],
        description="Order of sections in main column",
    )

    @model_validator(mode="after")
    def sort_by_priority(self) -> "Resume":
        """Sort entries by priority (lower = higher priority)."""
        self.skills = sorted(self.skills, key=lambda x: x.priority)
        self.experience = sorted(self.experience, key=lambda x: x.priority)
        self.education = sorted(self.education, key=lambda x: x.priority)
        self.projects = sorted(self.projects, key=lambda x: x.priority)
        return self


# ============================================================================
# Variant Overlay Models
# ============================================================================


class MergeStrategy(BaseModel):
    """Merge strategy configuration for list fields."""

    experience: Literal["replace", "append", "by_id"] = Field(
        default="by_id", description="How to merge experience entries"
    )
    education: Literal["replace", "append", "by_id"] = Field(
        default="by_id", description="How to merge education entries"
    )
    skills: Literal["replace", "append", "by_id"] = Field(
        default="replace", description="How to merge skill groups"
    )
    projects: Literal["replace", "append", "by_id"] = Field(
        default="by_id", description="How to merge projects"
    )
    certificates: Literal["replace", "append", "by_id"] = Field(
        default="by_id", description="How to merge certificates"
    )


class VariantOverlay(BaseModel):
    """A variant overlay that modifies the base resume."""

    name: str = Field(..., min_length=1, description="Variant name (e.g., 'ML Engineer')")
    description: str = Field(default="", description="Description of this variant")
    merge_strategy: MergeStrategy = Field(
        default_factory=MergeStrategy, description="How to merge list fields"
    )

    # Optional overrides for any resume field
    contact: dict | None = Field(default=None, description="Contact info overrides")
    summary: str | None = Field(default=None, description="Override summary")
    summary_in_sidebar: bool | None = Field(default=None, description="Override summary position")
    skills: list[SkillGroup] | None = Field(default=None, description="Skills to merge/replace")
    experience: list[ExperienceEntry] | None = Field(default=None, description="Experience to merge")
    education: list[Education] | None = Field(default=None, description="Education to merge")
    projects: list[Project] | None = Field(default=None, description="Projects to merge")
    certificates: list[Certificate] | None = Field(default=None, description="Certificates to merge")
    languages: list[Language] | None = Field(default=None, description="Languages to replace")
    hobbies: list[str] | None = Field(default=None, description="Hobbies to replace")
    sections_order: list[str] | None = Field(default=None, description="Override section order")

    # Overrides for specific items by ID
    experience_overrides: dict[str, dict] | None = Field(
        default=None, description="Override specific experience entries by ID"
    )
    education_overrides: dict[str, dict] | None = Field(
        default=None, description="Override specific education entries by ID"
    )
    project_overrides: dict[str, dict] | None = Field(
        default=None, description="Override specific projects by ID"
    )
