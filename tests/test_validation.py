"""Tests for YAML validation."""

import pytest
from pathlib import Path
import tempfile

from cvgen.loader import load_resume, load_variant, ResumeLoadError
from cvgen.models import Resume


class TestYAMLValidation:
    """Test suite for YAML validation."""

    def test_load_valid_resume(self, tmp_path: Path):
        """Test loading a valid resume YAML file."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("""
contact:
  name: "John Doe"
  title: "Software Engineer"
  email: "john@example.com"
  phone: "+1-555-1234"
  location: "New York, NY"

summary: "Experienced software engineer"

experience:
  - id: "job-1"
    company: "Tech Corp"
    title: "Senior Engineer"
    start_date: "01/2020"
    end_date: "Present"
    bullets:
      - text: "Built scalable systems"
        enabled: true

education:
  - id: "edu-1"
    institution: "MIT"
    degree: "BS"
    field: "Computer Science"
    end_date: "05/2019"
""")
        
        resume = load_resume(resume_yaml)
        
        assert resume.contact.name == "John Doe"
        assert resume.contact.email == "john@example.com"
        assert len(resume.experience) == 1
        assert resume.experience[0].company == "Tech Corp"

    def test_missing_required_field(self, tmp_path: Path):
        """Test error when required field is missing."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("""
contact:
  name: "John Doe"
  # Missing title and email
""")
        
        with pytest.raises(ResumeLoadError) as exc_info:
            load_resume(resume_yaml)
        
        assert "title" in str(exc_info.value.message).lower() or "email" in str(exc_info.value.message).lower()

    def test_invalid_email_format(self, tmp_path: Path):
        """Test error for invalid email format."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("""
contact:
  name: "John Doe"
  title: "Engineer"
  email: "not-an-email"
""")
        
        with pytest.raises(ResumeLoadError) as exc_info:
            load_resume(resume_yaml)
        
        assert "email" in str(exc_info.value.message).lower()

    def test_invalid_date_format(self, tmp_path: Path):
        """Test error for invalid date format."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("""
contact:
  name: "John Doe"
  title: "Engineer"
  email: "john@example.com"

experience:
  - id: "job-1"
    company: "Tech Corp"
    title: "Engineer"
    start_date: "2020-01-01"
    end_date: "Present"
""")
        
        with pytest.raises(ResumeLoadError) as exc_info:
            load_resume(resume_yaml)
        
        assert "MM/YYYY" in str(exc_info.value.message)

    def test_file_not_found(self, tmp_path: Path):
        """Test error when file doesn't exist."""
        with pytest.raises(ResumeLoadError) as exc_info:
            load_resume(tmp_path / "nonexistent.yaml")
        
        assert "not found" in str(exc_info.value.message).lower()

    def test_invalid_yaml_syntax(self, tmp_path: Path):
        """Test error for invalid YAML syntax."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("""
contact:
  name: "John Doe"
  title: "Engineer
  email: "broken syntax
""")
        
        with pytest.raises(ResumeLoadError) as exc_info:
            load_resume(resume_yaml)
        
        assert "Invalid YAML" in str(exc_info.value.message)

    def test_empty_file(self, tmp_path: Path):
        """Test error for empty YAML file."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("")
        
        with pytest.raises(ResumeLoadError) as exc_info:
            load_resume(resume_yaml)
        
        assert "Empty" in str(exc_info.value.message)

    def test_valid_variant(self, tmp_path: Path):
        """Test loading a valid variant overlay."""
        variant_yaml = tmp_path / "variant.yaml"
        variant_yaml.write_text("""
name: "ML Engineer"
description: "Tailored for ML positions"

summary: "Machine Learning Engineer with 5 years experience"

merge_strategy:
  experience: by_id
  skills: replace
""")
        
        variant = load_variant(variant_yaml)
        
        assert variant.name == "ML Engineer"
        assert variant.summary is not None
        assert variant.merge_strategy.experience == "by_id"

    def test_priority_sorting(self, tmp_path: Path):
        """Test that entries are sorted by priority."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("""
contact:
  name: "John Doe"
  title: "Engineer"
  email: "john@example.com"

experience:
  - id: "job-1"
    company: "Company A"
    title: "Engineer"
    start_date: "01/2020"
    end_date: "Present"
    priority: 3

  - id: "job-2"
    company: "Company B"
    title: "Senior Engineer"
    start_date: "01/2018"
    end_date: "12/2019"
    priority: 1

  - id: "job-3"
    company: "Company C"
    title: "Lead"
    start_date: "01/2015"
    end_date: "12/2017"
    priority: 2
""")
        
        resume = load_resume(resume_yaml)
        
        # Should be sorted by priority (1, 2, 3)
        assert resume.experience[0].company == "Company B"  # priority 1
        assert resume.experience[1].company == "Company C"  # priority 2
        assert resume.experience[2].company == "Company A"  # priority 3
