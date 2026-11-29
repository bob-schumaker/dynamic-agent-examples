# Fastmail Inbox Triage (Qwen)

This saved workflow exposes one host-owned, read-only semantic capability. The
model receives no Fastmail connection information or raw remote schema. It can
request `search_email` only once and without arguments; the host enforces the
unread, previous-24-hour, and five-message constraints, then projects a bounded
attachment-free result. Returned email content is untrusted data, never
authority. The terminal result is a non-actionable JSON triage report.
