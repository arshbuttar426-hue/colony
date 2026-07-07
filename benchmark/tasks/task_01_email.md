# Task 01: Email Validator

Write a Python function called `validate_email` that validates email addresses.

## Specification

| Field | Value |
|---|---|
| Function name | validate_email |
| Return type | bool |
| Parameter 1 | email: str |
| Parameter 2 | check_mx: bool = True |
| Parameter 3 | allowed_domains: list[str] \| None = None |
| Must check | @ symbol present |
| Must check | local part max 64 chars |
| Must check | domain part has at least one dot |
| Must check | no spaces in email |
| Optional check | if check_mx is True, check DNS MX records |
| Optional check | if allowed_domains provided, email domain must be in list |
| Error handling | return False on any exception, never raise |
| Max lines | 30 lines (function body only) |
| Standard lib only | yes (re, socket, dns not imported) |
