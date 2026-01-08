"""YAML loading and variant merging utilities."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from .models import (
    Bullet,
    Certificate,
    Education,
    ExperienceEntry,
    Project,
    Resume,
    SkillGroup,
    VariantOverlay,
)


class ResumeLoadError(Exception):
    """Raised when resume loading fails."""

    def __init__(self, message: str, errors: list[str] | None = None):
        self.message = message
        self.errors = errors or []
        super().__init__(message)


def _format_validation_error(e: ValidationError) -> list[str]:
    """Format Pydantic validation errors into friendly messages."""
    errors = []
    for error in e.errors():
        loc = " → ".join(str(x) for x in error["loc"])
        msg = error["msg"]
        errors.append(f"  • {loc}: {msg}")
    return errors


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML file and return its contents."""
    if not path.exists():
        raise ResumeLoadError(f"File not found: {path}")

    try:
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ResumeLoadError(f"Invalid YAML syntax in {path}: {e}") from e

    if data is None:
        raise ResumeLoadError(f"Empty YAML file: {path}")

    if not isinstance(data, dict):
        raise ResumeLoadError(f"YAML root must be a mapping, got {type(data).__name__}")

    return data


def load_resume(path: Path) -> Resume:
    """Load and validate a resume from a YAML file."""
    data = load_yaml(path)

    try:
        return Resume.model_validate(data)
    except ValidationError as e:
        errors = _format_validation_error(e)
        raise ResumeLoadError(
            f"Validation failed for {path.name}:\n" + "\n".join(errors),
            errors=errors,
        ) from e


def load_variant(path: Path) -> VariantOverlay:
    """Load and validate a variant overlay from a YAML file."""
    data = load_yaml(path)

    try:
        return VariantOverlay.model_validate(data)
    except ValidationError as e:
        errors = _format_validation_error(e)
        raise ResumeLoadError(
            f"Validation failed for variant {path.name}:\n" + "\n".join(errors),
            errors=errors,
        ) from e


def _merge_by_id(
    base_list: list[Any],
    overlay_list: list[Any],
    id_field: str = "id",
) -> list[Any]:
    """Merge two lists by matching items on their ID field."""
    # Create a dict of base items by ID
    base_dict = {getattr(item, id_field): item for item in base_list}

    # Process overlay items
    for overlay_item in overlay_list:
        item_id = getattr(overlay_item, id_field)
        if item_id in base_dict:
            # Merge the overlay item into the base item
            base_item = base_dict[item_id]
            merged_data = base_item.model_dump()
            overlay_data = overlay_item.model_dump(exclude_unset=True)
            merged_data.update(overlay_data)
            base_dict[item_id] = type(base_item).model_validate(merged_data)
        else:
            # Add new item
            base_dict[item_id] = overlay_item

    return list(base_dict.values())


def _apply_id_overrides(
    items: list[Any],
    overrides: dict[str, dict],
    id_field: str = "id",
) -> list[Any]:
    """Apply field overrides to specific items by ID."""
    result = []
    for item in items:
        item_id = getattr(item, id_field)
        if item_id in overrides:
            # Merge overrides into item
            item_data = item.model_dump()
            item_data.update(overrides[item_id])
            result.append(type(item).model_validate(item_data))
        else:
            result.append(item)
    return result


def merge_with_variant(base: Resume, variant: VariantOverlay) -> Resume:
    """Merge a variant overlay into a base resume."""
    # Start with a deep copy of base
    result_data = base.model_dump()

    # Override scalar/simple fields
    if variant.summary is not None:
        result_data["summary"] = variant.summary

    if variant.summary_in_sidebar is not None:
        result_data["summary_in_sidebar"] = variant.summary_in_sidebar

    if variant.sections_order is not None:
        result_data["sections_order"] = variant.sections_order

    if variant.hobbies is not None:
        result_data["hobbies"] = variant.hobbies

    if variant.languages is not None:
        result_data["languages"] = [lang.model_dump() for lang in variant.languages]

    # Override contact fields (partial merge)
    if variant.contact is not None:
        result_data["contact"].update(variant.contact)

    # Merge list fields based on strategy
    strategy = variant.merge_strategy

    # Experience
    if variant.experience is not None:
        if strategy.experience == "replace":
            result_data["experience"] = [exp.model_dump() for exp in variant.experience]
        elif strategy.experience == "append":
            result_data["experience"].extend([exp.model_dump() for exp in variant.experience])
        elif strategy.experience == "by_id":
            merged = _merge_by_id(base.experience, variant.experience)
            result_data["experience"] = [exp.model_dump() for exp in merged]

    # Education
    if variant.education is not None:
        if strategy.education == "replace":
            result_data["education"] = [edu.model_dump() for edu in variant.education]
        elif strategy.education == "append":
            result_data["education"].extend([edu.model_dump() for edu in variant.education])
        elif strategy.education == "by_id":
            merged = _merge_by_id(base.education, variant.education)
            result_data["education"] = [edu.model_dump() for edu in merged]

    # Skills
    if variant.skills is not None:
        if strategy.skills == "replace":
            result_data["skills"] = [sg.model_dump() for sg in variant.skills]
        else:
            # For skills, "by_id" matches on category name
            base_skills_dict = {sg.category: sg for sg in base.skills}
            for overlay_sg in variant.skills:
                if overlay_sg.category in base_skills_dict:
                    base_sg = base_skills_dict[overlay_sg.category]
                    merged_data = base_sg.model_dump()
                    overlay_data = overlay_sg.model_dump(exclude_unset=True)
                    merged_data.update(overlay_data)
                    base_skills_dict[overlay_sg.category] = SkillGroup.model_validate(merged_data)
                else:
                    base_skills_dict[overlay_sg.category] = overlay_sg
            result_data["skills"] = [sg.model_dump() for sg in base_skills_dict.values()]

    # Projects
    if variant.projects is not None:
        if strategy.projects == "replace":
            result_data["projects"] = [proj.model_dump() for proj in variant.projects]
        elif strategy.projects == "append":
            result_data["projects"].extend([proj.model_dump() for proj in variant.projects])
        elif strategy.projects == "by_id":
            merged = _merge_by_id(base.projects, variant.projects)
            result_data["projects"] = [proj.model_dump() for proj in merged]

    # Certificates
    if variant.certificates is not None:
        if strategy.certificates == "replace":
            result_data["certificates"] = [cert.model_dump() for cert in variant.certificates]
        elif strategy.certificates == "append":
            result_data["certificates"].extend([cert.model_dump() for cert in variant.certificates])
        elif strategy.certificates == "by_id":
            merged = _merge_by_id(base.certificates, variant.certificates)
            result_data["certificates"] = [cert.model_dump() for cert in merged]

    # Validate and return merged resume
    result = Resume.model_validate(result_data)

    # Apply ID-specific overrides
    if variant.experience_overrides:
        result.experience = _apply_id_overrides(
            result.experience, variant.experience_overrides
        )

    if variant.education_overrides:
        result.education = _apply_id_overrides(
            result.education, variant.education_overrides
        )

    if variant.project_overrides:
        result.projects = _apply_id_overrides(
            result.projects, variant.project_overrides
        )

    return result


def diff_resume_variant(base: Resume, variant: VariantOverlay) -> dict[str, Any]:
    """Generate a human-readable diff between base resume and variant overlay."""
    diffs: dict[str, Any] = {"name": variant.name, "changes": []}

    if variant.summary is not None:
        diffs["changes"].append({
            "field": "summary",
            "action": "replaced",
            "new_value": variant.summary[:100] + "..." if len(variant.summary) > 100 else variant.summary,
        })

    if variant.summary_in_sidebar is not None:
        diffs["changes"].append({
            "field": "summary_in_sidebar",
            "action": "changed",
            "old_value": base.summary_in_sidebar,
            "new_value": variant.summary_in_sidebar,
        })

    if variant.sections_order is not None:
        diffs["changes"].append({
            "field": "sections_order",
            "action": "reordered",
            "new_value": variant.sections_order,
        })

    if variant.experience is not None:
        strategy = variant.merge_strategy.experience
        exp_ids = [exp.id for exp in variant.experience]
        diffs["changes"].append({
            "field": "experience",
            "action": strategy,
            "affected_ids": exp_ids,
        })

    if variant.experience_overrides:
        for exp_id, overrides in variant.experience_overrides.items():
            diffs["changes"].append({
                "field": f"experience[{exp_id}]",
                "action": "overridden",
                "fields": list(overrides.keys()),
            })

    if variant.skills is not None:
        categories = [sg.category for sg in variant.skills]
        diffs["changes"].append({
            "field": "skills",
            "action": variant.merge_strategy.skills,
            "categories": categories,
        })

    if variant.education is not None:
        edu_ids = [edu.id for edu in variant.education]
        diffs["changes"].append({
            "field": "education",
            "action": variant.merge_strategy.education,
            "affected_ids": edu_ids,
        })

    if variant.projects is not None:
        proj_ids = [proj.id for proj in variant.projects]
        diffs["changes"].append({
            "field": "projects",
            "action": variant.merge_strategy.projects,
            "affected_ids": proj_ids,
        })

    if variant.certificates is not None:
        cert_ids = [cert.id for cert in variant.certificates]
        diffs["changes"].append({
            "field": "certificates",
            "action": variant.merge_strategy.certificates,
            "affected_ids": cert_ids,
        })

    if variant.languages is not None:
        diffs["changes"].append({
            "field": "languages",
            "action": "replaced",
            "languages": [lang.name for lang in variant.languages],
        })

    if variant.hobbies is not None:
        diffs["changes"].append({
            "field": "hobbies",
            "action": "replaced",
            "new_value": variant.hobbies,
        })

    return diffs
