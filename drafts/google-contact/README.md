# Draft: self-managed contact form

This branch is a draft and is not the published form. The website remains on its existing mail-app flow.

The proposed endpoint is a Google Apps Script web app owned and authorized by Steve. Deploy it to run as the owner and allow public access so customers need no Google login. It uses MailApp with a fixed destination and visitor reply-to; it must not log or commit submissions. Google processes submitted information.

Before release:
1. Create an Apps Script project in Steve's account, paste Code.gs, and authorize the MailApp scope. Limit access to the minimum needed.
2. Deploy a test web app and point contact-draft.html at its /exec URL. A normal HTML POST is used so success/error responses can be shown without relying on cross-origin fetch.
3. Check success from a signed-out browser, mobile and desktop, then verify receipt and reply-to using harmless test data. Check invalid fields, honeypot, rate limit, quota exhaustion, errors and direct-email fallback.
4. The cache-based global rate cap is only basic abuse mitigation, not per-user rate limiting; Apps Script caching can evict data and an attacker could consume the limit. Assess monitoring, spam handling, privacy disclosures and a robust fallback before public use.
5. Only after real tests succeed, integrate the form in the existing styled website and update its notice; do not imply delivery or booking if the service did not confirm it.

Do not store customer messages in this public repository. Never put passwords, OAuth tokens or private keys in it.
