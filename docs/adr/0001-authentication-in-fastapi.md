# Authentication implemented in FastAPI rather than bought

The stack originally specified Neon Auth, which has since been renamed to
Managed Better Auth and moved to Beta, placing Beta software on the critical
path between this project and any product code at all. Authentication is
instead implemented in FastAPI, using Google OAuth 2.0 through Authlib, with an
opaque session identifier in an `HttpOnly`, `Secure`, `SameSite=Lax` cookie and
the session record owned by the backend. This keeps domain logic in Python
where architecture principle 2 already places it, and it removes the last
third-party claim that slice 3 existed to test.

## Considered Options

- **Managed Better Auth.** Rejected because Beta software on the critical path
  is a poor trade against work measured in days rather than weeks.
- **Better Auth self-hosted.** Coherent, since principle 2 assigns sessions to
  the Start server, but it would place authentication in TypeScript while every
  other piece of domain logic lives in Python.
- **Email and password, hand-written.** Rejected outright. Storing passwords is
  the specific thing that makes self-implemented authentication reckless, and
  verification and reset flows would require an email provider, contradicting
  the decision to add no new services.
- **Clerk or WorkOS.** Rejected because user records would leave the project's
  own database, which was the original reason for choosing a Neon-hosted
  service in the first place.

## Consequences

No password is ever stored and no email service is required, so the largest
risks of writing authentication are absent by construction rather than
mitigated. What remains genuinely this project's responsibility is session
handling, meaning cookie flags, state validation against cross-site request
forgery, and revocation, and slice 3 reviews those deliberately. Seeding a test
user for Playwright becomes an ordinary database insert, which retired a
recorded risk outright. Google is the sole provider, on the grounds that
everyone holding a GitHub account also holds a Google one.
