"""DSPy seam for AI-assisted writing.

DSPy is a declared dependency but an LM is NOT required to run the app —
`writing_feedback` raises a clear error if no LM is configured. Configure via:

    import dspy
    dspy.configure(lm=dspy.LM("openai/gpt-4o-mini"))

or point at the GLM Modal endpoint from the environment.
"""

from __future__ import annotations

from core.domain import Document
from core.services.markdown import to_markdown


def writing_feedback(doc: Document) -> str:
    import dspy  # deferred: importing dspy is slow and optional at runtime

    if dspy.settings.lm is None:
        raise RuntimeError(
            "No DSPy LM configured. Call dspy.configure(lm=...) before requesting feedback."
        )

    class Feedback(dspy.Signature):
        """Give concise, actionable feedback on a piece of writing."""

        draft: str = dspy.InputField()
        feedback: str = dspy.OutputField(desc="3 specific suggestions, one line each")

    return dspy.Predict(Feedback)(draft=to_markdown(doc)).feedback
