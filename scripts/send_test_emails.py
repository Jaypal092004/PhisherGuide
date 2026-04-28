"""
Send a batch of test emails to the PhisherGuide API for dashboard demo.
"""
import requests
import uuid

API_URL = "http://localhost:8000/analyze"

test_emails = [
    {
        "message_id": str(uuid.uuid4()),
        "sender": "security@paypal-verification.com",
        "recipient": "employee@company.com",
        "subject": "URGENT: Your account has been suspended",
        "body": "Dear customer, Your account has been temporarily suspended due to unauthorized activity. Please verify your identity immediately to restore access.",
        "urls": ["http://paypal-update-account.com/login-verify-now"],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "noreply@amazon-secure-update.com",
        "recipient": "user@company.com",
        "subject": "Action Required: Verify your Amazon account",
        "body": "Your Amazon account has been flagged. Click below to verify your identity and avoid account closure.",
        "urls": ["http://amazon-secure-login.com/verify-account"],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "it-support@company.com",
        "recipient": "staff@company.com",
        "subject": "Weekly Team Meeting Notes",
        "body": "Hi team, please find attached the meeting notes from this week. Nothing urgent.",
        "urls": [],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "admin@m1crosoft-support.net",
        "recipient": "cto@company.com",
        "subject": "IMMEDIATE: Password reset required",
        "body": "Your Microsoft 365 password will expire in 24 hours. Click here to reset it immediately or lose access to all services.",
        "urls": ["http://m1crosoft-password-reset.net/auth/login", "http://m1crosoft-support.net/verify"],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "newsletter@techcrunch.com",
        "recipient": "dev@company.com",
        "subject": "TechCrunch Daily: AI Funding Surges",
        "body": "Good morning! Here is your daily tech roundup. AI funding reached new highs this quarter.",
        "urls": ["https://techcrunch.com/2026/04/28/ai-funding"],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "billing@netflix-account-update.com",
        "recipient": "user2@company.com",
        "subject": "Your Netflix payment failed - Update now",
        "body": "We were unable to process your payment. Update your billing information within 48 hours to avoid account suspension.",
        "urls": ["http://netflix-billing-update.com/payment"],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "hr@company.com",
        "recipient": "allstaff@company.com",
        "subject": "Updated PTO Policy for Q2 2026",
        "body": "Please review the updated PTO policy document attached. Changes take effect May 1st.",
        "urls": [],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "support@chase-bank-alerts.com",
        "recipient": "finance@company.com",
        "subject": "Unauthorized transaction detected on your account",
        "body": "We detected a suspicious transaction of $4,999.99. If this was not you, click here immediately to secure your account.",
        "urls": ["http://chase-secure-verify.com/fraud-alert"],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "jira@atlassian.net",
        "recipient": "dev@company.com",
        "subject": "JIRA-4521: Bug fix deployed to staging",
        "body": "The fix for JIRA-4521 has been deployed to the staging environment. Please verify.",
        "urls": ["https://company.atlassian.net/browse/JIRA-4521"],
        "html_body": ""
    },
    {
        "message_id": str(uuid.uuid4()),
        "sender": "ceo@apple-id-verification.com",
        "recipient": "exec@company.com",
        "subject": "Apple ID locked - Verify immediately",
        "body": "Your Apple ID has been locked for security reasons. Verify your identity now to regain access to all Apple services.",
        "urls": ["http://apple-id-verify-now.com/unlock", "http://apple-secure-login.com/auth"],
        "html_body": ""
    },
]

if __name__ == "__main__":
    print(f"Sending {len(test_emails)} test emails to {API_URL}...")
    print("-" * 80)

    for i, email_data in enumerate(test_emails):
        try:
            r = requests.post(API_URL, json=email_data, timeout=30)
            result = r.json()
            subj = email_data["subject"][:50]
            score = result.get("threat_score", "N/A")
            verdict = result.get("verdict", "N/A")
            action = result.get("action", "N/A")
            print(f"  [{i+1:>2}] {subj:<52} Score: {score:>6} | {verdict:<12} | {action}")
        except Exception as e:
            print(f"  [{i+1:>2}] ERROR: {e}")

    print("-" * 80)
    print("Done! All test emails sent. Check the dashboard at http://localhost:8000/dashboard")
