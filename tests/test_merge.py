"""Tests for variant overlay merging."""

import pytest
from pathlib import Path

from cvgen.loader import load_resume, load_variant, merge_with_variant
from cvgen.models import (
    Resume,
    VariantOverlay,
    MergeStrategy,
    ContactInfo,
    ExperienceEntry,
    Bullet,
    SkillGroup,
    Skill,
)


class TestMergeStrategies:
    """Test suite for variant merge strategies."""

    @pytest.fixture
    def base_resume(self) -> Resume:
        """Create a base resume for testing."""
        return Resume(
            contact=ContactInfo(
                name="John Doe",
                title="Data Scientist",
                email="john@example.com",
                location="New York",
            ),
            summary="Original summary",
            experience=[
                ExperienceEntry(
                    id="job-1",
                    company="Company A",
                    title="Data Scientist",
                    start_date="01/2020",
                    end_date="Present",
                    bullets=[
                        Bullet(text="Built ML models", enabled=True),
                        Bullet(text="Led team of 5", enabled=True),
                    ],
                ),
                ExperienceEntry(
                    id="job-2",
                    company="Company B",
                    title="Junior Data Scientist",
                    start_date="01/2018",
                    end_date="12/2019",
                    bullets=[
                        Bullet(text="Analyzed data", enabled=True),
                    ],
                ),
            ],
            skills=[
                SkillGroup(
                    category="Programming",
                    skills=[
                        Skill(name="Python", level=5),
                        Skill(name="SQL", level=4),
                    ],
                ),
            ],
        )

    def test_scalar_override(self, base_resume: Resume):
        """Test that scalar fields are overridden."""
        variant = VariantOverlay(
            name="ML Engineer",
            summary="New ML-focused summary",
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        assert merged.summary == "New ML-focused summary"
        assert merged.contact.name == "John Doe"  # Unchanged

    def test_contact_partial_merge(self, base_resume: Resume):
        """Test that contact fields are partially merged."""
        variant = VariantOverlay(
            name="ML Engineer",
            contact={"title": "ML Engineer"},
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        assert merged.contact.title == "ML Engineer"
        assert merged.contact.name == "John Doe"  # Unchanged
        assert merged.contact.email == "john@example.com"  # Unchanged

    def test_experience_replace_strategy(self, base_resume: Resume):
        """Test experience list replace strategy."""
        variant = VariantOverlay(
            name="Test",
            merge_strategy=MergeStrategy(experience="replace"),
            experience=[
                ExperienceEntry(
                    id="new-job",
                    company="New Company",
                    title="New Title",
                    start_date="01/2022",
                    end_date="Present",
                ),
            ],
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        assert len(merged.experience) == 1
        assert merged.experience[0].company == "New Company"

    def test_experience_append_strategy(self, base_resume: Resume):
        """Test experience list append strategy."""
        variant = VariantOverlay(
            name="Test",
            merge_strategy=MergeStrategy(experience="append"),
            experience=[
                ExperienceEntry(
                    id="new-job",
                    company="New Company",
                    title="New Title",
                    start_date="01/2022",
                    end_date="Present",
                ),
            ],
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        assert len(merged.experience) == 3
        companies = [exp.company for exp in merged.experience]
        assert "Company A" in companies
        assert "Company B" in companies
        assert "New Company" in companies

    def test_experience_by_id_strategy(self, base_resume: Resume):
        """Test experience list by_id merge strategy."""
        variant = VariantOverlay(
            name="Test",
            merge_strategy=MergeStrategy(experience="by_id"),
            experience=[
                ExperienceEntry(
                    id="job-1",  # Existing ID
                    company="Company A",
                    title="Senior Data Scientist",  # Updated title
                    start_date="01/2020",
                    end_date="Present",
                ),
            ],
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        assert len(merged.experience) == 2
        job1 = next(exp for exp in merged.experience if exp.id == "job-1")
        assert job1.title == "Senior Data Scientist"
        assert job1.company == "Company A"

    def test_experience_overrides(self, base_resume: Resume):
        """Test experience_overrides for targeted field updates."""
        variant = VariantOverlay(
            name="Test",
            experience_overrides={
                "job-1": {"title": "ML Engineer"},
            },
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        job1 = next(exp for exp in merged.experience if exp.id == "job-1")
        assert job1.title == "ML Engineer"
        assert job1.company == "Company A"  # Unchanged

    def test_skills_replace_strategy(self, base_resume: Resume):
        """Test skills replace strategy."""
        variant = VariantOverlay(
            name="Test",
            merge_strategy=MergeStrategy(skills="replace"),
            skills=[
                SkillGroup(
                    category="ML",
                    skills=[
                        Skill(name="TensorFlow", level=5),
                        Skill(name="PyTorch", level=4),
                    ],
                ),
            ],
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        assert len(merged.skills) == 1
        assert merged.skills[0].category == "ML"

    def test_sections_order_override(self, base_resume: Resume):
        """Test sections_order override."""
        variant = VariantOverlay(
            name="Test",
            sections_order=["experience", "summary", "education"],
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        assert merged.sections_order == ["experience", "summary", "education"]

    def test_hobbies_override(self, base_resume: Resume):
        """Test hobbies override."""
        variant = VariantOverlay(
            name="Test",
            hobbies=["Hiking", "Reading"],
        )
        
        merged = merge_with_variant(base_resume, variant)
        
        assert merged.hobbies == ["Hiking", "Reading"]


class TestMergeFromFiles:
    """Test merging from actual YAML files."""

    def test_merge_from_example_files(self, tmp_path: Path):
        """Test merging real YAML files."""
        base_yaml = tmp_path / "resume.yaml"
        base_yaml.write_text("""
contact:
  name: "Jane Doe"
  title: "Data Scientist"
  email: "jane@example.com"

summary: "Original summary"

experience:
  - id: "job-1"
    company: "Tech Corp"
    title: "Data Scientist"
    start_date: "01/2020"
    end_date: "Present"
    bullets:
      - text: "Built models"
        enabled: true

skills:
  - category: "Programming"
    skills:
      - name: "Python"
        level: 5
""")
        
        variant_yaml = tmp_path / "variant.yaml"
        variant_yaml.write_text("""
name: "ML Engineer Variant"

summary: "ML-focused summary"

experience_overrides:
  job-1:
    title: "ML Engineer"
""")
        
        base = load_resume(base_yaml)
        variant = load_variant(variant_yaml)
        merged = merge_with_variant(base, variant)
        
        assert merged.summary == "ML-focused summary"
        assert merged.experience[0].title == "ML Engineer"
        assert merged.contact.name == "Jane Doe"
