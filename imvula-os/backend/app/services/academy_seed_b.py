"""Academy seed content — Part B (modules 4-5)."""

MODULES_B = [
    {
        "slug": "data-protection-popia",
        "title": "Data Protection & POPIA",
        "description": "Understand South Africa's POPIA law and your daily responsibilities as an employee handling personal data.",
        "category": "compliance",
        "difficulty": "intermediate",
        "estimated_minutes": 10,
        "order_index": 4,
        "content": (
            "The Protection of Personal Information Act (POPIA) came into force in South Africa in July 2021. It governs how organisations collect, store, and process personal information.\n\n"
            "Personal information under POPIA includes: names, ID numbers, email addresses, phone numbers, physical addresses, financial data, biometric data, and even opinions about a person.\n\n"
            "Your daily responsibilities:\n"
            "• Collect only what you need. If a form asks for a date of birth but you don't use it, remove it.\n"
            "• Use data only for the stated purpose. Customer emails from a checkout should not be reused for marketing without consent.\n"
            "• Store data securely. No personal data on personal devices, no unencrypted USBs.\n"
            "• Do not share data casually. CC'ing 50 customers on an email exposes all their addresses. Use BCC.\n"
            "• Report breaches. If personal data leaks, POPIA requires disclosure within a reasonable time.\n\n"
            "Data subject rights: individuals have the right to access, correct, and delete their data.\n\n"
            "Penalties for non-compliance: fines up to R10 million, imprisonment up to 10 years, or both."
        ),
        "questions": [
            ("Which of the following is personal information under POPIA?",
             "A customer's email address",
             "A customer's ID number",
             "A customer's purchase history",
             "All of the above",
             "d",
             "POPIA is broad. Anything that identifies a person is protected, including derived data like purchase history."),
            ("You want to email 200 customers about a new product. What is the safest POPIA-compliant way?",
             "Add all 200 to the 'To' field",
             "CC all 200 so everyone sees who else received it",
             "Use BCC, or better, a proper mailing tool, and ensure customers consented to marketing",
             "Just email the first 100",
             "c",
             "Never expose email addresses to each other. Marketing emails also require prior consent under POPIA."),
            ("You discover that a customer's payment data has been leaked. What do you do?",
             "Delete the evidence and hope nobody notices",
             "Report it internally and follow the incident response procedure — POPIA requires disclosure",
             "Wait 30 days and see if anyone complains",
             "Tell the customer personally and keep it off the record",
             "b",
             "POPIA mandates prompt breach disclosure. Concealing a breach is a criminal offence under the Act."),
        ],
    },
    {
        "slug": "incident-reporting",
        "title": "Incident Reporting",
        "description": "How to recognise, report, and respond to security incidents within your organisation.",
        "category": "response",
        "difficulty": "beginner",
        "estimated_minutes": 5,
        "order_index": 5,
        "content": (
            "Speed matters. Most damaging breaches become catastrophic because someone noticed something odd and said nothing for days. Your job when something looks wrong is not to investigate — it is to report immediately.\n\n"
            "What counts as an incident:\n"
            "• A suspicious email (even if you didn't click)\n"
            "• A login attempt you didn't make\n"
            "• A file that suddenly appeared or disappeared\n"
            "• Your computer running slowly or making unusual network activity\n"
            "• A colleague acting strangely online (compromised account)\n"
            "• A lost laptop, phone, or USB drive\n"
            "• A colleague accidentally sharing data with the wrong person\n\n"
            "What to do:\n"
            "1. Do not try to fix it yourself. You may destroy evidence.\n"
            "2. Do not discuss it in group chats or wide emails.\n"
            "3. Report to your security team or line manager immediately.\n"
            "4. Preserve evidence: take screenshots, note the time, don't delete the suspicious email.\n"
            "5. Disconnect from the network if you suspect compromise (but don't turn it off).\n\n"
            "What not to fear: reporting is never punished. Silence is."
        ),
        "questions": [
            ("You clicked a suspicious link in an email and entered your password before realising it was phishing. What do you do?",
             "Hope the attacker doesn't use it",
             "Delete the email and pretend it didn't happen",
             "Immediately report to IT, change your password, enable MFA if not already on",
             "Wait to see if anything happens",
             "c",
             "Time-critical. Report immediately. Every minute the attacker has your password is a minute they can access more systems."),
            ("Your laptop was stolen at a coffee shop. Is this a security incident you need to report?",
             "No, it's a personal loss",
             "Only if the laptop contained sensitive data",
             "Yes — immediately — a stolen laptop with company access is a potential data breach",
             "Only if you had client files on it",
             "c",
             "A stolen laptop is an incident. Corporate access tokens, cached credentials, and saved data are at risk. Report within minutes."),
            ("A colleague's email account sends you a strange message asking for a favour (gift card, transfer, urgent file). What is the safest first step?",
             "Do the favour — it's from a colleague",
             "Reply asking them to confirm",
             "Assume the account is compromised, report to IT, and call the colleague on a known number",
             "Ignore it",
             "c",
             "Compromised colleague accounts are common. Never respond via the same channel — verify via phone."),
        ],
    },
]
