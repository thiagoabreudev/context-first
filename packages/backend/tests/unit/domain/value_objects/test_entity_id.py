"""
Unit tests for entity ID generation functions.

Tests verify:
- Correct format (prefix + 12 hex chars)
- Uniqueness (no duplicates in 1000 generations)
- Correct prefixes for each entity type
- Correct total length
"""

import re
from typing import Callable

import pytest

from src.domain.value_objects import (
    generate_project_id,
    generate_demand_id,
    generate_metaspec_id,
    generate_checkpoint_id,
)


class TestProjectIdGeneration:
    """Test suite for generate_project_id()."""

    def test_format_is_correct(self):
        """ID should match format 'proj_xxxxxxxxxxxx' (12 hex chars)."""
        project_id = generate_project_id()

        # Verify prefix
        assert project_id.startswith("proj_")

        # Verify format with regex (prefix + 12 hex chars)
        pattern = r"^proj_[0-9a-f]{12}$"
        assert re.match(pattern, project_id), f"ID '{project_id}' does not match expected pattern"

    def test_length_is_correct(self):
        """Total length should be 17 chars (proj_ = 5 + 12 hex)."""
        project_id = generate_project_id()
        assert len(project_id) == 17

    def test_uniqueness(self):
        """Generate 1000 IDs and verify no duplicates."""
        ids = [generate_project_id() for _ in range(1000)]
        unique_ids = set(ids)

        assert len(unique_ids) == 1000, f"Found {1000 - len(unique_ids)} duplicate IDs"

    def test_hex_characters_only(self):
        """Suffix should contain only valid hex characters."""
        project_id = generate_project_id()
        suffix = project_id[5:]  # Remove "proj_" prefix

        # All chars should be valid hex (0-9, a-f)
        assert all(c in "0123456789abcdef" for c in suffix)


class TestDemandIdGeneration:
    """Test suite for generate_demand_id()."""

    def test_format_is_correct(self):
        """ID should match format 'dem_xxxxxxxxxxxx' (12 hex chars)."""
        demand_id = generate_demand_id()

        # Verify prefix
        assert demand_id.startswith("dem_")

        # Verify format with regex (prefix + 12 hex chars)
        pattern = r"^dem_[0-9a-f]{12}$"
        assert re.match(pattern, demand_id), f"ID '{demand_id}' does not match expected pattern"

    def test_length_is_correct(self):
        """Total length should be 16 chars (dem_ = 4 + 12 hex)."""
        demand_id = generate_demand_id()
        assert len(demand_id) == 16

    def test_uniqueness(self):
        """Generate 1000 IDs and verify no duplicates."""
        ids = [generate_demand_id() for _ in range(1000)]
        unique_ids = set(ids)

        assert len(unique_ids) == 1000, f"Found {1000 - len(unique_ids)} duplicate IDs"

    def test_hex_characters_only(self):
        """Suffix should contain only valid hex characters."""
        demand_id = generate_demand_id()
        suffix = demand_id[4:]  # Remove "dem_" prefix

        # All chars should be valid hex (0-9, a-f)
        assert all(c in "0123456789abcdef" for c in suffix)


class TestMetaspecIdGeneration:
    """Test suite for generate_metaspec_id()."""

    def test_format_is_correct(self):
        """ID should match format 'spec_xxxxxxxxxxxx' (12 hex chars)."""
        metaspec_id = generate_metaspec_id()

        # Verify prefix
        assert metaspec_id.startswith("spec_")

        # Verify format with regex (prefix + 12 hex chars)
        pattern = r"^spec_[0-9a-f]{12}$"
        assert re.match(pattern, metaspec_id), f"ID '{metaspec_id}' does not match expected pattern"

    def test_length_is_correct(self):
        """Total length should be 17 chars (spec_ = 5 + 12 hex)."""
        metaspec_id = generate_metaspec_id()
        assert len(metaspec_id) == 17

    def test_uniqueness(self):
        """Generate 1000 IDs and verify no duplicates."""
        ids = [generate_metaspec_id() for _ in range(1000)]
        unique_ids = set(ids)

        assert len(unique_ids) == 1000, f"Found {1000 - len(unique_ids)} duplicate IDs"

    def test_hex_characters_only(self):
        """Suffix should contain only valid hex characters."""
        metaspec_id = generate_metaspec_id()
        suffix = metaspec_id[5:]  # Remove "spec_" prefix

        # All chars should be valid hex (0-9, a-f)
        assert all(c in "0123456789abcdef" for c in suffix)


class TestCheckpointIdGeneration:
    """Test suite for generate_checkpoint_id()."""

    def test_format_is_correct(self):
        """ID should match format 'ckpt_xxxxxxxxxxxx' (12 hex chars)."""
        checkpoint_id = generate_checkpoint_id()

        # Verify prefix
        assert checkpoint_id.startswith("ckpt_")

        # Verify format with regex (prefix + 12 hex chars)
        pattern = r"^ckpt_[0-9a-f]{12}$"
        assert re.match(pattern, checkpoint_id), f"ID '{checkpoint_id}' does not match expected pattern"

    def test_length_is_correct(self):
        """Total length should be 17 chars (ckpt_ = 5 + 12 hex)."""
        checkpoint_id = generate_checkpoint_id()
        assert len(checkpoint_id) == 17

    def test_uniqueness(self):
        """Generate 1000 IDs and verify no duplicates."""
        ids = [generate_checkpoint_id() for _ in range(1000)]
        unique_ids = set(ids)

        assert len(unique_ids) == 1000, f"Found {1000 - len(unique_ids)} duplicate IDs"

    def test_hex_characters_only(self):
        """Suffix should contain only valid hex characters."""
        checkpoint_id = generate_checkpoint_id()
        suffix = checkpoint_id[5:]  # Remove "ckpt_" prefix

        # All chars should be valid hex (0-9, a-f)
        assert all(c in "0123456789abcdef" for c in suffix)


class TestIdGenerationCrossFunction:
    """Test suite for cross-function behavior."""

    @pytest.mark.parametrize("generator,expected_prefix", [
        (generate_project_id, "proj_"),
        (generate_demand_id, "dem_"),
        (generate_metaspec_id, "spec_"),
        (generate_checkpoint_id, "ckpt_"),
    ])
    def test_correct_prefix_for_each_type(self, generator: Callable[[], str], expected_prefix: str):
        """Each generator should produce IDs with correct prefix."""
        generated_id = generator()
        assert generated_id.startswith(expected_prefix)

    def test_ids_from_different_generators_are_different(self):
        """IDs from different generators should be distinguishable by prefix."""
        project_id = generate_project_id()
        demand_id = generate_demand_id()
        metaspec_id = generate_metaspec_id()
        checkpoint_id = generate_checkpoint_id()

        # All should be unique (different prefixes guarantee this)
        ids = {project_id, demand_id, metaspec_id, checkpoint_id}
        assert len(ids) == 4

    def test_no_collision_across_1000_ids_from_all_generators(self):
        """Generate 250 IDs from each generator, verify all 1000 are unique."""
        all_ids = []

        all_ids.extend([generate_project_id() for _ in range(250)])
        all_ids.extend([generate_demand_id() for _ in range(250)])
        all_ids.extend([generate_metaspec_id() for _ in range(250)])
        all_ids.extend([generate_checkpoint_id() for _ in range(250)])

        unique_ids = set(all_ids)
        assert len(unique_ids) == 1000, f"Found {1000 - len(unique_ids)} duplicate IDs across all generators"
