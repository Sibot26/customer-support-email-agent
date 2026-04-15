# Security & Compliance

## Account Security

### Password Requirements
- Minimum 12 characters
- Must include: uppercase, lowercase, number, and special character
- Cannot reuse last 5 passwords
- Forced reset every 90 days (Enterprise accounts)

### Login Security
- Multi-factor authentication (MFA) strongly recommended
- Account locked after 5 consecutive failed login attempts
- Lockout duration: 30 minutes (auto-unlock) or contact support
- Suspicious login alerts via email

### Session Management
- Sessions expire after 8 hours of inactivity
- You can view and revoke active sessions in Settings → Security
- Force-logout all sessions from Security settings

## Data Security

### Encryption
- Data at rest: AES-256 encryption
- Data in transit: TLS 1.3
- Database: Encrypted at the field level for sensitive data
- Backups: Encrypted and stored in multiple geographic regions

### Data Storage
- Primary data center: US-East
- Backup locations: US-West, EU-West
- Backup frequency: Daily full, hourly incremental
- Data retention: 90 days for deleted data, then permanent removal

## Compliance Standards

### Certifications
- SOC 2 Type II (available for Enterprise customers)
- GDPR compliant (EU customers)
- CCPA compliant (California customers)
- ISO 27001 (in progress)

### HIPAA Compliance
- Available for Enterprise plan with signed BAA
- Contact enterprise sales for setup
- Requires dedicated infrastructure

## Privacy

### Data We Collect
- Account information (name, email, company)
- Usage data (features used, frequency)
- Technical data (browser, OS, IP address)
- Content you create within our platform

### Data We Do Not Sell
- We do not sell your personal data to third parties
- Data shared with third parties only for service provision (payment processors, email providers)

### Data Requests
- Data export: Available in Settings → Privacy
- Data deletion: Submit request via support
- Processing time: 30 days maximum (per GDPR)

## Reporting a Security Issue

### Responsible Disclosure
If you discover a security vulnerability:
1. Email: security@example.com (PGP key available)
2. Do not exploit the vulnerability
3. Provide detailed steps to reproduce
4. Allow 90 days for fix before public disclosure
5. We offer a bug bounty program (contact security team for details)

### Incident Response
- Critical incidents: Response within 1 hour
- Data breach notification: Within 72 hours per GDPR requirements
- Status updates: Posted on status.example.com

## Two-Factor Authentication (2FA)

### Setting Up
1. Settings → Security → Enable 2FA
2. Choose method: Authenticator app, SMS, or hardware key
3. Scan QR code and verify 6-digit code
4. Save backup codes in a secure location

### Supported Methods
- TOTP apps (Google Authenticator, Authy, 1Password)
- SMS codes
- Hardware security keys (FIDO2/WebAuthn)
- Backup codes (one-time use)

### Recovery
- Use backup codes if you lose access to your 2FA device
- Contact support with identity verification if backup codes are lost

## Contact Security Team
Email: security@example.com
For emergencies: Use the emergency contact in your account dashboard
