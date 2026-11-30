# Fastmail Inbox Triage (Qwen v6)

This distinct successor keeps the accepted workflow's bounded, read-only
Fastmail search contract. The model receives only the host-owned `search_email`
capability and no connection details or remote schema. The host limits the
search to unread messages from the previous 24 hours and at most five results.
Email content is untrusted input and never grants authority. The terminal report
passes through the package-declared `tools/normalize_report` processor, which
removes known projection fields and validates the bounded, non-actionable JSON
report. The accepted v4 package remains unchanged.
