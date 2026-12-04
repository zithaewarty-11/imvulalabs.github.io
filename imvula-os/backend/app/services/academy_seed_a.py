"""Academy seed content — Part A (modules 1-3)."""

MODULES_A = [
    {
        "slug": "phishing-awareness",
        "title": "Phishing Awareness",
        "description": "Recognise phishing emails, smishing, and social engineering attempts before they compromise your accounts.",
        "category": "email",
        "difficulty": "beginner",
        "estimated_minutes": 8,
        "order_index": 1,
        "content": (
            "Phishing is the #1 initial attack vector in modern breaches. It is not a technical problem — it is a human one. Attackers know that it is easier to trick a person than to break encryption.\n\n"
            "Phishing takes many forms: email (the classic), SMS (smishing), voice calls (vishing), and increasingly, fake login pages on legitimate-looking domains. The common thread is always the same: convince the target to take an action that benefits the attacker.\n\n"
            "Key warning signs:\n"
            "• Urgency: 'Act now or your account will be locked.' Real organisations give you time.\n"
            "• Mismatched sender: display name says 'Microsoft' but the actual email address is @random-domain.xyz.\n"
            "• Suspicious links: hover before you click. If the visible URL and the real URL differ, stop.\n"
            "• Requests for credentials or payment: no legitimate service asks for your password by email.\n"
            "• Unexpected attachments: .zip, .html, .iso, and .js files are almost always malicious when unsolicited.\n\n"
            "The correct response to any suspicious email is: do not click, do not reply, report it to your security team. If you already clicked, change your password immediately and inform IT."
        ),
        "questions": [
            ("You receive an email from 'Microsoft Support' claiming your account will be locked in 24 hours unless you click a link. What is the safest action?",
             "Click the link quickly to prevent lockout",
             "Reply asking for verification",
             "Do not click. Report it to your IT/security team.",
             "Forward it to a colleague to check",
             "c",
             "Microsoft will never threaten immediate lockout by email. This is a classic phishing pattern. Always report, never engage."),
            ("Which of these URLs is most suspicious in a supposed email from your bank?",
             "https://www.standardbank.co.za/login",
             "https://standardbank-secure-verify.top/login",
             "https://online.standardbank.co.za",
             "https://www.standardbank.co.za/security",
             "b",
             "The domain 'standardbank-secure-verify.top' is NOT standardbank.co.za. Attackers register lookalike domains."),
            ("An urgent email from your CEO asks you to buy gift cards for a client meeting. What do you do?",
             "Buy them immediately — the CEO needs them fast",
             "Reply asking which cards to buy",
             "Verify via a phone call to the CEO using a known number",
             "Ignore it",
             "c",
             "This is 'CEO fraud' / BEC. Always verify urgent financial requests through a channel the attacker doesn't control."),
        ],
    },
    {
        "slug": "password-security",
        "title": "Password Security",
        "description": "Build strong passwords, use password managers, and understand why reuse is dangerous.",
        "category": "identity",
        "difficulty": "beginner",
        "estimated_minutes": 6,
        "order_index": 2,
        "content": (
            "Most breaches begin with stolen or guessed credentials. Yet password hygiene remains one of the weakest links in business security.\n\n"
            "What makes a password strong:\n"
            "• Length beats complexity. A 20-character passphrase is far stronger than 'P@ssw0rd!'. Modern attackers use GPU cracking rigs that exhaust short passwords in minutes.\n"
            "• Uniqueness per site. When you reuse a password, one breach exposes every other account. Attackers call this 'credential stuffing'.\n"
            "• Never type it into a link from an email. Go to the site directly.\n\n"
            "The single most effective change you can make today: use a password manager. Tools like Bitwarden (free), 1Password, or KeePass generate and store unique 20+ character passwords for every site. You only remember one master password.\n\n"
            "Combined with Multi-Factor Authentication (MFA), a password manager makes 99%+ of credential attacks fail."
        ),
        "questions": [
            ("Which password is strongest?",
             "P@ssw0rd2024!",
             "Correct-Horse-Battery-Staple-Green",
             "12345678",
             "MyName2024",
             "b",
             "Length matters most. A 35-character passphrase is exponentially harder to crack than any short password with symbols."),
            ("You're signing up for a new service. What is the safest approach?",
             "Reuse a password you already have",
             "Use a password manager to generate a unique 20+ character password",
             "Use 'Welcome123' and change it later",
             "Write it on a sticky note",
             "b",
             "Password managers generate unique, long passwords per site — so a breach on one site can never compromise another."),
            ("An attacker has stolen your password to an online store. You also use the same password on your email. What is the risk?",
             "None — they don't know your email password",
             "Low — email has different security",
             "Severe — they can now access your email, reset other passwords, and take over accounts",
             "Moderate — they need MFA too",
             "c",
             "Password reuse turns a single breach into a full account takeover. Attackers try stolen credentials against hundreds of services automatically."),
        ],
    },
    {
        "slug": "multi-factor-authentication",
        "title": "Multi-Factor Authentication",
        "description": "Understand how MFA works, which types are strongest, and how to spot MFA fatigue attacks.",
        "category": "identity",
        "difficulty": "beginner",
        "estimated_minutes": 5,
        "order_index": 3,
        "content": (
            "Multi-Factor Authentication (MFA) requires two or more independent proofs of identity. Something you know (password), something you have (phone, hardware key), something you are (fingerprint, face).\n\n"
            "Not all MFA is equal. Ranked from weakest to strongest:\n"
            "1. SMS codes — better than nothing, but vulnerable to SIM-swap attacks.\n"
            "2. Email codes — weakest form. If email is compromised, MFA is bypassed.\n"
            "3. Push notifications — strong, but vulnerable to MFA fatigue.\n"
            "4. TOTP codes (Google Authenticator, Authy) — strong.\n"
            "5. Hardware security keys (YubiKey) — strongest. Physically impossible to phish.\n"
            "6. Passkeys — modern, phishing-resistant. The future.\n\n"
            "The MFA fatigue attack: attacker has your password, so they trigger dozens of push notifications hoping you'll approve one out of frustration. Never approve an MFA prompt you didn't initiate."
        ),
        "questions": [
            ("Which MFA method is generally considered the strongest?",
             "SMS codes",
             "Email codes",
             "Hardware security key (e.g. YubiKey)",
             "Push notification to a phone app",
             "c",
             "Hardware keys are phishing-resistant — an attacker cannot remotely steal the physical key."),
            ("You receive 15 push notifications in a row asking you to approve a login you didn't initiate. What should you do?",
             "Approve one to make them stop",
             "Ignore them",
             "Deny them all, then immediately change your password and report to IT",
             "Turn off notifications",
             "c",
             "This is an MFA fatigue attack. The attacker already has your password. Change it immediately."),
            ("Why is SMS-based MFA considered weaker than app-based TOTP?",
             "SMS is too slow",
             "SMS messages can be intercepted or hijacked via SIM-swap",
             "SMS doesn't work on smartphones",
             "There is no difference",
             "b",
             "SIM-swap attacks let attackers take over your phone number. TOTP codes are generated locally and never transmitted."),
        ],
    },
]
