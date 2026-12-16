"""Independent clean-room AWW tokenizer prototype.

This module is independently authored from behavior-level Phase 1-5 requirements.
No original AWW 0.1.0 source code was copied/adapted/refactored.
"""

from .tokenizer import AwwCleanroomTokenizer, AwwTokenizerConfig, TokenizerError

__all__ = ["AwwCleanroomTokenizer", "AwwTokenizerConfig", "TokenizerError"]
__version__ = "0.1.0"
