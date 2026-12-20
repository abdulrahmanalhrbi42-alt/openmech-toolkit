# Contributing

We welcome practical examples, bug fixes and additional fundamental engineering models.

1. Open an issue describing the calculation, its scope, units, sign conventions and an independently checkable example.
2. Fork the repository and create a branch.
3. Install for development: `python -m pip install -e .`.
4. Implement the smallest focused change, with clear input validation and docstrings.
5. Add regression tests using a hand calculation, a known closed-form solution or a properly cited reference. Do not copy proprietary tables or textbook exercises.
6. Run `python -m unittest discover -s tests -v`.
7. Update the README or API reference if public behavior changes.
8. Open a pull request and explain how to reproduce and verify the result.

## Review checklist

- State every required unit, sign convention and assumption.
- Verify formulas, edge cases and invalid input.
- Keep the core dependency-free unless a dependency is explicitly justified.
- Prefer transparent calculations over opaque approximations.
- Do not represent educational output as certified design guidance.
- Use respectful, constructive communication.

Contributions must be suitable for distribution under the project's MIT license.
