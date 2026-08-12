import re

def validate_emails(email_list: list[str]) -> list[bool]:
    """Validates a list of email addresses."""
    pattern = r"^[a-zA-Z0-9]+@[a-zA-Z0-9]+.[a-zA-Z]{2,}$"
    results = []
    for email in email_list:
        match = re.match(pattern, email)
        results.append(bool(match))
    return results

def validate_emails2(email_list: list[str]) -> list[bool]:
    """Validates a list of email addresses."""
    pattern = r"^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    results = []
    for email in email_list:
        match = re.match(pattern, email)
        results.append(bool(match))
    return results

# Test:
emails = ["user@example.com", "test.name@domain.ch",
          "info@bfh.ch", "no-reply@sub.domain.com"]

print(validate_emails(emails))
print(validate_emails2(emails))
# Expected: [True, True, True, True]
# Actual:   [True, False, True, False]  ← Warum?
