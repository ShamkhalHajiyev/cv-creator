"""Tag-based filtering for resume content."""

from __future__ import annotations

import copy
from typing import TypeVar

from .models import (
    Bullet,
    Certificate,
    Education,
    ExperienceEntry,
    Project,
    Resume,
    Skill,
    SkillGroup,
)


T = TypeVar("T")


def _has_matching_tags(
    item_tags: list[str],
    include_tags: set[str] | None,
    exclude_tags: set[str] | None,
) -> bool:
    """Check if an item's tags match the filter criteria.

    Returns True if:
    - No include_tags specified, OR item has at least one include_tag
    - AND item has no exclude_tags
    """
    # If item has exclude tags, filter it out
    if exclude_tags and any(tag in exclude_tags for tag in item_tags):
        return False

    # If include_tags specified, item must have at least one
    if include_tags:
        return any(tag in include_tags for tag in item_tags)

    # No include filter, item passes
    return True


def _filter_bullets(
    bullets: list[Bullet],
    include_tags: set[str] | None,
    exclude_tags: set[str] | None,
) -> list[Bullet]:
    """Filter bullets by tags."""
    result = []
    for bullet in bullets:
        if not bullet.enabled:
            continue

        # Bullets without tags are always included (unless disabled)
        if not bullet.tags:
            result.append(bullet)
        elif _has_matching_tags(bullet.tags, include_tags, exclude_tags):
            result.append(bullet)

    return result


def _filter_skills(
    skill_groups: list[SkillGroup],
    include_tags: set[str] | None,
    exclude_tags: set[str] | None,
) -> list[SkillGroup]:
    """Filter skill groups and individual skills by tags."""
    result = []
    for group in skill_groups:
        if not group.enabled:
            continue

        filtered_skills = []
        for skill in group.skills:
            if not skill.enabled:
                continue

            # Skills without tags are always included
            if not skill.tags:
                filtered_skills.append(skill)
            elif _has_matching_tags(skill.tags, include_tags, exclude_tags):
                filtered_skills.append(skill)

        if filtered_skills:
            # Create new group with filtered skills
            new_group = group.model_copy(update={"skills": filtered_skills})
            result.append(new_group)

    return result


def _filter_experience(
    experience: list[ExperienceEntry],
    include_tags: set[str] | None,
    exclude_tags: set[str] | None,
) -> list[ExperienceEntry]:
    """Filter experience entries and their bullets by tags."""
    result = []
    for entry in experience:
        if not entry.enabled:
            continue

        # Check entry-level tags
        if entry.tags:
            if not _has_matching_tags(entry.tags, include_tags, exclude_tags):
                continue

        # Filter bullets within the entry
        filtered_bullets = _filter_bullets(entry.bullets, include_tags, exclude_tags)

        # Include entry if it has matching tags OR has filtered bullets
        # (entries without tags are included if they have any bullets left)
        if not entry.tags or _has_matching_tags(entry.tags, include_tags, exclude_tags):
            new_entry = entry.model_copy(update={"bullets": filtered_bullets})
            result.append(new_entry)

    return result


def _filter_projects(
    projects: list[Project],
    include_tags: set[str] | None,
    exclude_tags: set[str] | None,
) -> list[Project]:
    """Filter projects by tags."""
    result = []
    for project in projects:
        if not project.enabled:
            continue

        # Projects without tags are always included
        if not project.tags:
            filtered_bullets = _filter_bullets(project.bullets, include_tags, exclude_tags)
            result.append(project.model_copy(update={"bullets": filtered_bullets}))
        elif _has_matching_tags(project.tags, include_tags, exclude_tags):
            filtered_bullets = _filter_bullets(project.bullets, include_tags, exclude_tags)
            result.append(project.model_copy(update={"bullets": filtered_bullets}))

    return result


def _filter_education(education: list[Education]) -> list[Education]:
    """Filter education entries by enabled status."""
    return [edu for edu in education if edu.enabled]


def _filter_certificates(certificates: list[Certificate]) -> list[Certificate]:
    """Filter certificates by enabled status."""
    return [cert for cert in certificates if cert.enabled]


def filter_by_tags(
    resume: Resume,
    include_tags: set[str] | None = None,
    exclude_tags: set[str] | None = None,
) -> Resume:
    """Filter resume content by tags.

    Args:
        resume: The resume to filter
        include_tags: If specified, only include items with at least one of these tags.
                     Items without tags are always included.
        exclude_tags: Exclude items that have any of these tags.

    Returns:
        A new Resume with filtered content.
    """
    # Create filtered versions of each section
    filtered_skills = _filter_skills(resume.skills, include_tags, exclude_tags)
    filtered_experience = _filter_experience(resume.experience, include_tags, exclude_tags)
    filtered_projects = _filter_projects(resume.projects, include_tags, exclude_tags)
    filtered_education = _filter_education(resume.education)
    filtered_certificates = _filter_certificates(resume.certificates)
    filtered_languages = [lang for lang in resume.languages if lang.enabled]

    # Return new resume with filtered content
    return resume.model_copy(
        update={
            "skills": filtered_skills,
            "experience": filtered_experience,
            "projects": filtered_projects,
            "education": filtered_education,
            "certificates": filtered_certificates,
            "languages": filtered_languages,
        }
    )
