"""
Entity ID Generation Functions

Centralizes ID generation for all domain entities.
IDs use prefixes for readability and 12-character UUID hex strings.

IAD-8: Use Cases + Application Layer
"""

import uuid


def generate_project_id() -> str:
    """
    Generate unique ID for Project entity.

    Returns:
        str: ID in format 'proj_xxxxxxxxxxxx' (12 hex chars)

    Example:
        >>> id = generate_project_id()
        >>> id.startswith('proj_')
        True
        >>> len(id)
        17  # 'proj_' (5) + 12 hex chars
    """
    return f"proj_{uuid.uuid4().hex[:12]}"


def generate_demand_id() -> str:
    """
    Generate unique ID for Demand entity.

    Returns:
        str: ID in format 'dem_xxxxxxxxxxxx' (12 hex chars)

    Example:
        >>> id = generate_demand_id()
        >>> id.startswith('dem_')
        True
        >>> len(id)
        16  # 'dem_' (4) + 12 hex chars
    """
    return f"dem_{uuid.uuid4().hex[:12]}"


def generate_metaspec_id() -> str:
    """
    Generate unique ID for Metaspec entity.

    Returns:
        str: ID in format 'spec_xxxxxxxxxxxx' (12 hex chars)

    Example:
        >>> id = generate_metaspec_id()
        >>> id.startswith('spec_')
        True
        >>> len(id)
        17  # 'spec_' (5) + 12 hex chars
    """
    return f"spec_{uuid.uuid4().hex[:12]}"


def generate_checkpoint_id() -> str:
    """
    Generate unique ID for Checkpoint entity.

    Returns:
        str: ID in format 'ckpt_xxxxxxxxxxxx' (12 hex chars)

    Example:
        >>> id = generate_checkpoint_id()
        >>> id.startswith('ckpt_')
        True
        >>> len(id)
        17  # 'ckpt_' (5) + 12 hex chars
    """
    return f"ckpt_{uuid.uuid4().hex[:12]}"
