"""Tests for PDF/HTML rendering."""

import pytest
from pathlib import Path

from cvgen.loader import load_resume
from cvgen.renderer import render_html, render_pdf


class TestRendering:
    """Test suite for HTML/PDF rendering."""

    @pytest.fixture
    def sample_resume_yaml(self, tmp_path: Path) -> Path:
        """Create a sample resume YAML file."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("""
contact:
  name: "Jane Doe"
  title: "Senior Data Scientist"
  email: "jane.doe@example.com"
  phone: "+1-555-123-4567"
  location: "San Francisco, CA"
  linkedin: "linkedin.com/in/janedoe"

summary: |
  Results-driven data scientist with 5+ years of experience 
  building production ML systems.

skills:
  - category: "Programming"
    skills:
      - name: "Python"
        level: 5
      - name: "SQL"
        level: 5
      - name: "R"
        level: 3

  - category: "Machine Learning"
    skills:
      - name: "TensorFlow"
        level: 4
      - name: "PyTorch"
        level: 4
      - name: "Scikit-learn"
        level: 5

experience:
  - id: "job-1"
    company: "Tech Corp"
    location: "San Francisco, CA"
    title: "Senior Data Scientist"
    start_date: "01/2020"
    end_date: "Present"
    bullets:
      - text: "Led team of 5 data scientists to build ML pipeline"
        enabled: true
      - text: "Improved model accuracy by 25%"
        enabled: true

  - id: "job-2"
    company: "Startup Inc"
    location: "New York, NY"
    title: "Data Scientist"
    start_date: "06/2018"
    end_date: "12/2019"
    bullets:
      - text: "Built recommendation engine serving 1M users"
        enabled: true

education:
  - id: "edu-1"
    institution: "Stanford University"
    degree: "Master of Science"
    field: "Computer Science"
    location: "Stanford, CA"
    end_date: "06/2018"

certificates:
  - id: "cert-1"
    name: "AWS ML Specialty"
    issuer: "Amazon"
    date: "2022"

languages:
  - name: "English"
    level: "Native"
  - name: "Spanish"
    level: "Fluent"

hobbies:
  - "Machine Learning Research"
  - "Open Source"
""")
        return resume_yaml

    def test_render_html(self, sample_resume_yaml: Path):
        """Test HTML rendering produces valid output."""
        resume = load_resume(sample_resume_yaml)
        html = render_html(resume, theme="modern-blue")
        
        # Check basic HTML structure
        assert "<!DOCTYPE html>" in html
        assert "Jane Doe" in html
        assert "Senior Data Scientist" in html
        assert "Tech Corp" in html
        assert "Python" in html
        assert "Results-driven" in html

    def test_render_html_monochrome_theme(self, sample_resume_yaml: Path):
        """Test HTML rendering with monochrome theme."""
        resume = load_resume(sample_resume_yaml)
        html = render_html(resume, theme="monochrome")
        
        assert "<!DOCTYPE html>" in html
        assert "Jane Doe" in html

    def test_render_pdf(self, sample_resume_yaml: Path, tmp_path: Path):
        """Test PDF rendering produces a valid file."""
        resume = load_resume(sample_resume_yaml)
        html = render_html(resume, theme="modern-blue")
        
        output_pdf = tmp_path / "output.pdf"
        render_pdf(html, output_pdf)
        
        # Check file was created
        assert output_pdf.exists()
        assert output_pdf.stat().st_size > 0
        
        # Check PDF magic bytes
        with open(output_pdf, "rb") as f:
            magic = f.read(5)
        assert magic == b"%PDF-"

    def test_render_pdf_monochrome(self, sample_resume_yaml: Path, tmp_path: Path):
        """Test PDF rendering with monochrome theme."""
        resume = load_resume(sample_resume_yaml)
        html = render_html(resume, theme="monochrome")
        
        output_pdf = tmp_path / "output_mono.pdf"
        render_pdf(html, output_pdf)
        
        assert output_pdf.exists()
        assert output_pdf.stat().st_size > 0

    def test_html_contains_all_sections(self, sample_resume_yaml: Path):
        """Test that HTML contains all resume sections."""
        resume = load_resume(sample_resume_yaml)
        html = render_html(resume, theme="modern-blue")
        
        # Check for key sections
        assert "EXPERIENCE" in html
        assert "EDUCATION" in html
        assert "SKILLS" in html
        assert "CERTIFICATIONS" in html or "CERTIFICATES" in html
        assert "LANGUAGES" in html

    def test_html_contact_info(self, sample_resume_yaml: Path):
        """Test that HTML contains contact information."""
        resume = load_resume(sample_resume_yaml)
        html = render_html(resume, theme="modern-blue")
        
        assert "jane.doe@example.com" in html
        assert "+1-555-123-4567" in html
        assert "San Francisco, CA" in html
        assert "linkedin.com/in/janedoe" in html

    def test_html_experience_formatting(self, sample_resume_yaml: Path):
        """Test experience section formatting."""
        resume = load_resume(sample_resume_yaml)
        html = render_html(resume, theme="modern-blue")
        
        # Check company and dates
        assert "Tech Corp" in html
        assert "01/2020" in html
        assert "Present" in html
        
        # Check bullets
        assert "Led team of 5" in html
        assert "Improved model accuracy" in html

    def test_html_education_formatting(self, sample_resume_yaml: Path):
        """Test education section formatting."""
        resume = load_resume(sample_resume_yaml)
        html = render_html(resume, theme="modern-blue")
        
        assert "Stanford University" in html
        assert "Master of Science" in html
        assert "Computer Science" in html

    def test_summary_in_sidebar(self, tmp_path: Path):
        """Test summary placement in sidebar."""
        resume_yaml = tmp_path / "resume.yaml"
        resume_yaml.write_text("""
contact:
  name: "Test User"
  title: "Engineer"
  email: "test@example.com"

summary: "Test summary"
summary_in_sidebar: true
""")
        
        resume = load_resume(resume_yaml)
        html = render_html(resume, theme="modern-blue")
        
        # Summary should be in sidebar section
        assert "sidebar-section" in html
        assert "Test summary" in html
