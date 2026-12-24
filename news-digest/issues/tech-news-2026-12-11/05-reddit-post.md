# Reddit post (draft)

Two versions. Check each subreddit's rules before posting; r/cybersecurity and r/technology both restrict self-promotion, so post without links to your own pages.

---

## Version A: r/cybersecurity

**Title:** Week roundup: five vendors with actively exploited critical bugs, plus the AI cryptanalysis fallout (Chrome P-256 CA distrust in March)

Putting this together mostly for my own tracking. Corrections welcome.

**Actively exploited this week**

- Fortinet FortiManager / FortiAnalyzer, CVE-2026-147577 (CVSS 9.6). Unauth code execution via the admin interface. Fixed in 8.0.3 and 7.6.9. IOC: /tmp/a_auth_keys.bak. CISA KEV deadline 13 Dec. https://thehackernews.com/2026/12/critical-fortinet-flaw-allowing.html
- ASP.NET on IIS "NemesIIS", CVE-2026-142748 (CVSS 9.8). Huntress counted 2,261 compromised hosts across about 1,437 orgs as of 10 Dec. Patch plus reboot, then rotate machine keys, since attackers have been stealing them. https://thehackernews.com/2026/12/critical-aspnet-nemesiis-flaw-under.html
- PAN-OS SAML, CVE-2026-0342 (CVSS 8.3). Only if a SAML auth profile is active. DoS into maintenance mode, or requests to internal services. Cloud NGFW not affected. KEV deadline 24 Dec. https://thehackernews.com/2026/12/palo-alto-networks-warns-of-exploited.html
- F5 BIG-IP critical RCE: https://thehackernews.com/2026/12/f5-warns-of-two-actively-exploited.html
- Cisco Secure Email Gateway root via header parsing: https://thehackernews.com/2026/12/hackers-exploit-cisco-secure-email.html
- Ivanti ITSM (CVSS 10.0), exploitation attempts one day after the patch: https://thehackernews.com/2026/12/attackers-target-ivanti-itsm-just-one.html

**Not exploited yet but worth a look**

- orjson has five unpatched memory safety and parsing bugs (Trail of Bits and OpenAI). Maintainer unresponsive since August. Options are stdlib json, pydantic_core, or the meteorjson fork. https://thehackernews.com/2026/12/python-library-with-238-million-monthly.html
- Apache httpd HTTP/2 memory corruption, fixed in 2.4.72.

**The crypto situation**

OpenAI and Anthropic confirmed on 5 Dec that unreleased models found weaknesses in widely used public-key cryptography. No algorithm named. NYT reports it was an elliptic curve weakness. NSA/CISA say no immediate widespread threat, but NSA told NSS owners to move to PQC now. https://thehackernews.com/2026/12/openai-and-anthropic-confirm.html

The part with a hard deadline: Chrome will distrust chains containing an ECDSA P-256 CA key from 15 March 2027. One CT log analysis puts P-256 CAs at about 27.5% of November issuance, and Google Trust Services WE1 is a common one. It is the CA key in the chain that matters, not your leaf key, and hybrid key exchange does not satisfy it. https://thehackernews.com/2026/12/google-chrome-to-distrust-p-256-ca-keys.html

Separate from all that, Anthropic's lattice paper on ML-KEM/ML-DSA is a theoretical quantum attack that a review group called "galactic" in cost. Not the same thing.

**AI agent abuse**

Microsoft wrote up a ClickFix campaign that installs a fake PDF Viewer extension, then installs OpenCode and feeds it attacker prompts on an hourly scheduled task. Removing just the extension leaves persistence in place. https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html

Anyone already working through the P-256 chain issue? Curious how many of your certs it touches.

---

## Version B: r/technology

**Title:** AI models found weaknesses in widely used encryption, and Chrome will start blocking some certificates in March 2027

OpenAI and Anthropic confirmed this month that their researchers found weaknesses in the mathematics behind cryptography commonly used on the internet. The flaws were found while testing unreleased AI models. The companies have not said which algorithm is affected, and the NSA, CISA and the White House cyber office say there is no immediate, widespread threat.

What has changed is the timeline. The NSA told operators of national security systems to move to post-quantum cryptography immediately. Google Chrome will stop trusting certificate chains that include an ECDSA P-256 certificate authority key from 15 March 2027, which one analysis says covers around a quarter of recently issued certificates. Cloudflare moved its post-quantum target from 2029 to 2027, and Let's Encrypt plans quantum-resistant certificates from February.

The same week, Microsoft's president Brad Smith asked Congress to pass AI safety laws in the first half of 2027, including testing frontier models before release, and Anthropic changed its usage policy to forbid using Claude to develop ways of breaking widely used cryptography.

Sources:
- https://thehackernews.com/2026/12/openai-and-anthropic-confirm.html
- https://thehackernews.com/2026/12/nsa-urges-immediate-post-quantum.html
- https://thehackernews.com/2026/12/google-chrome-to-distrust-p-256-ca-keys.html
- https://blogs.microsoft.com/blog/2026/12/08/ai-safety-cant-wait/
- https://claude.com/changelog/cyber-safeguards-cryptanalysis
