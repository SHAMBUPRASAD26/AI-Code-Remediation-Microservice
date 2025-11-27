import difflib


def generate_diff(original_code: str, fixed_code: str, language: str) -> str:
    """
    Generate a unified diff between original and fixed code.
    """
    original_lines = original_code.splitlines(keepends=True)
    fixed_lines = fixed_code.splitlines(keepends=True)

    diff_lines = difflib.unified_diff(
        original_lines,
        fixed_lines,
        fromfile=f"original.{language}",
        tofile=f"fixed.{language}",
        lineterm=""
    )
    return "".join(diff_lines)
