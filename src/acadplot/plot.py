# Backward-compatible alias: ``from acadplot.plot import ...`` keeps working.
from . import *  # noqa: F401,F403
from . import __all__  # noqa: F401
