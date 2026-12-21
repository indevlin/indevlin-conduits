"""The Indevlin Game System's formats: a game's folder and manifest, bundle.json, and the commands IGS takes.

The content documents themselves are defined by the JSON Schemas in the IGS repository's schemas/, which
the runtime reads too.
"""

from . import bundle, commands, project

__all__ = ['bundle', 'commands', 'project']
