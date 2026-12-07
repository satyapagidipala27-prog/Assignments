from app.utils.logger import redact_secrets


def test_log_redaction_masks_common_secret_formats():
    message = "api_key=abc123 Bearer tokenvalue sk-abcdefghijklmnop password=hunter2"
    redacted = redact_secrets(message)
    assert "abc123" not in redacted
    assert "tokenvalue" not in redacted
    assert "sk-abcdefghijklmnop" not in redacted
    assert "hunter2" not in redacted
