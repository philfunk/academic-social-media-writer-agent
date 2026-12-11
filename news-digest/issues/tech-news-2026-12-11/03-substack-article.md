# Substack article (draft)

Suggested title: The week AI cracked open the crypto question
Suggested subtitle: Post-quantum deadlines arrived early, five vendors had exploited critical bugs, and attackers started borrowing AI agents. A plain-English roundup for the week ending 11 December 2026.
Suggested email subject line: AI found a crack in encryption. Here is what changed this week.

---

Most weeks, the tech news splits neatly into security, AI and business. This week those three kept running into each other. The biggest AI story was a security story, the biggest security story had a deadline set by a browser, and the policy debate was driven by both.

I have put the most urgent items first. If you only have two minutes, read the short version and the patch list. Everything is sourced, and the links go to the original reporting.

## The short version

Three things happened this week that matter for almost anyone who runs or depends on technology.

First, AI models found real weaknesses in the cryptography the internet runs on, and the response from governments and browsers was fast. Second, a long list of critical bugs in firewalls, web servers and management tools moved from "patch soon" to "already being exploited". Third, attackers are now using AI coding agents as part of their toolkits, while lawmakers and AI companies argue about how fast rules should arrive.

Here is each part in order, with sources at the end of each section.

## 1. AI found a weakness in everyday cryptography

On 5 December, OpenAI and Anthropic confirmed that their researchers had separately found weaknesses in the mathematics behind cryptography that is widely used on the internet. The flaws turned up while the companies were testing unreleased models. The New York Times reported that Anthropic found an elliptic curve weakness in October and that OpenAI largely reproduced it in November. Neither company has named the affected algorithm, and both say there is no immediate threat to the public. NIST's post-quantum standards are reported to be unaffected.

The reaction tells you how seriously it is being taken:

- The NSA told owners of national security systems to move to post-quantum cryptography immediately. A joint statement from NSA, CISA and the White House cyber office said the findings "do not present an immediate and widespread threat", but the guidance still calls for inventories, upgrades and replacement plans now.
- Google Chrome will stop trusting website certificate chains that include a certificate authority key using ECDSA P-256, starting 15 March 2027. One analysis found that CAs using P-256 keys signed about 27.5% of certificates issued in November. Site owners have roughly three months to check their full chain, intermediates included.
- Cloudflare pulled its full post-quantum target forward from 2029 to 2027. Let's Encrypt plans quantum-resistant certificates from early February 2027. OpenAI and Anthropic both say they will move their own systems in the first half of 2027.
- Anthropic updated its usage policy to bar using Claude to develop methods for breaking widely used cryptography.

Separately, Anthropic published research on 1 December describing a theoretical quantum attack on the maths behind ML-KEM and ML-DSA, the new NIST post-quantum standards. An independent review group called the computing cost "galactic" and said the practical impact is small. That is a different finding from the one that triggered the NSA warning.

What to do: if you run public websites, check whether any certificate in your chain uses a P-256 CA key and get a replacement chain before March. If you run a security programme, start or speed up your cryptography inventory. You will need it either way.

Sources:
- [OpenAI and Anthropic confirm internet cryptography weaknesses (The Hacker News)](https://thehackernews.com/2026/12/openai-and-anthropic-confirm.html)
- [NSA urges immediate post-quantum migration (The Hacker News)](https://thehackernews.com/2026/12/nsa-urges-immediate-post-quantum.html)
- [Chrome to distrust P-256 CA keys in March 2027 (The Hacker News)](https://thehackernews.com/2026/12/google-chrome-to-distrust-p-256-ca-keys.html)
- [Claude finds quantum attack on ML-KEM and ML-DSA maths, far from practical (The Hacker News)](https://thehackernews.com/2026/12/anthropics-ai-discovers-new-attack-on.html)
- [NSA, AI labs and the encryption finding (New York Times)](https://www.nytimes.com/2026/12/07/us/politics/nsa-encryption-ai.html)
- [Anthropic usage policy change on cryptanalysis](https://claude.com/changelog/cyber-safeguards-cryptanalysis)

## 2. Patch now: bugs that are already being exploited

Most weeks have a few critical bugs. This week had an unusual number that attackers were already using. If you are responsible for any of these products, these come first.

**Fortinet FortiManager and FortiAnalyzer (CVE-2026-147577, CVSS 9.6).** An authentication bypass lets an attacker with no login run code through the admin interface. Fortinet confirms active exploitation, and CISA has given US federal agencies until 13 December to patch. Fixed in 8.0.3 and 7.6.9. A file at /tmp/a_auth_keys.bak is a sign of compromise.

**Microsoft ASP.NET on IIS, "NemesIIS" (CVE-2026-142748, CVSS 9.8).** Remote code execution with no login on IIS servers running .NET Framework 3.5 or 4.x. Huntress counted 2,261 compromised hosts across about 1,437 organisations as of 10 December. Attackers are dropping web shells, stealing ASP.NET machine keys and installing Cobalt Strike. Install the 8 December .NET Framework update and reboot, then rotate machine keys, because patching does not remove access an attacker already has.

**Palo Alto Networks PAN-OS (CVE-2026-0342, CVSS 8.3).** Affects firewalls and Panorama with SAML authentication turned on. A crafted SAML response can crash the firewall into maintenance mode or make it send requests to internal services. Palo Alto has seen exploit attempts, and the CISA deadline is 24 December. Cloud NGFW is not affected.

**Also exploited or under attack this week:** a critical F5 BIG-IP remote code execution bug, a Cisco Secure Email Gateway flaw that gives root, and an Ivanti ITSM bug rated CVSS 10.0 that attackers went after one day after the fix shipped.

**Patched but serious:** Apache HTTP Server fixed a critical HTTP/2 memory bug in version 2.4.72. Microsoft's December Patch Tuesday covered 1,329 flaws, according to CyberScoop.

**Unpatched, and worth knowing about:** orjson, a Python JSON library with about 238 million downloads a month, has five unfixed flaws reported by Trail of Bits and OpenAI. The maintainer has not responded since August. No attacks have been reported, but the advice is to move untrusted JSON handling to Python's built-in json module or pydantic_core, or to use Trail of Bits' temporary fork, meteorjson.

Sources:
- [Fortinet flaw under active exploitation (The Hacker News)](https://thehackernews.com/2026/12/critical-fortinet-flaw-allowing.html)
- [NemesIIS ASP.NET flaw under mass exploitation (The Hacker News)](https://thehackernews.com/2026/12/critical-aspnet-nemesiis-flaw-under.html)
- [Palo Alto PAN-OS SAML flaw exploited (The Hacker News)](https://thehackernews.com/2026/12/palo-alto-networks-warns-of-exploited.html)
- [F5 warns of two actively exploited flaws (The Hacker News)](https://thehackernews.com/2026/12/f5-warns-of-two-actively-exploited.html)
- [Cisco Secure Email Gateway flaw exploited (The Hacker News)](https://thehackernews.com/2026/12/hackers-exploit-cisco-secure-email.html)
- [Ivanti ITSM targeted a day after patch (The Hacker News)](https://thehackernews.com/2026/12/attackers-target-ivanti-itsm-just-one.html)
- [Apache patches critical HTTP/2 flaw (The Hacker News)](https://thehackernews.com/2026/12/apache-patches-critical-http2-flaw-that.html)
- [Microsoft December 2026 Patch Tuesday (CyberScoop)](https://cyberscoop.com/microsoft-december-2026-patch-tuesday-1329-vulnerabilities/)
- [orjson unpatched code execution flaws (The Hacker News)](https://thehackernews.com/2026/12/python-library-with-238-million-monthly.html)

## 3. Attackers are putting AI agents to work

Microsoft researchers described a campaign aimed at crypto users that starts with a fake CAPTCHA. The page tells the victim to paste a command into the Windows Run box. That command installs a fake "PDF Viewer" browser extension that steals cookies and form data, then downloads the OpenCode AI coding agent and feeds it the attacker's instructions every hour. Removing the extension alone does not fix it; the scheduled task and the agent runner have to go too.

It is one example of a wider pattern. In the same weeks, The Hacker News covered a Docker Sandboxes flaw that let malicious AI agent kit updates steal developers' API keys, and Microsoft described an AI-assisted attack that took over three servers at an internet provider in 13 minutes. The Associated Press reported AI-enabled attacks on unemployment systems in more than 17 US states since 4 December.

The practical lesson is old advice with a new reason behind it: block users from running pasted commands, allow only approved browser extensions, and treat any AI agent on a work machine as software that can be given instructions by someone else.

Sources:
- [Hackers turn OpenCode AI coding agent into an attack tool (The Hacker News)](https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html)
- [Docker Sandboxes flaw and AI agent kit updates (The Hacker News)](https://thehackernews.com/2026/12/docker-sandboxes-flaw-lets-malicious-ai.html)
- [Microsoft details AI-assisted ISP attack (The Hacker News)](https://thehackernews.com/2026/12/microsoft-details-ai-assisted-isp.html)
- [Unemployment systems offline after cyberattacks (Associated Press)](https://apnews.com/article/unemployment-systems-offline-cyberattacks-dcaa6e2515043c3442e8b0be5e305b6e)

## 4. AI policy: the calls for rules got louder

On 8 December, Microsoft president Brad Smith asked Congress to pass broad AI safety laws in the first half of 2027, including mandatory testing of frontier models before release. He said the technology is "moving faster than our collective ability to keep the public safe".

Other signals from the same week:

- Axios reported that national security officials worry the most advanced models are built in loosely secured offices, mostly in the Bay Area, where many staff can reach unreleased models.
- The UK AI Security Institute published its first draft technical best practices for frontier AI development.
- Senator Josh Hawley introduced a bill for a one-year moratorium on new AI data centre construction.
- The House added three chip export control bills to the defence bill. It also added the STOP CSAM Act, which critics say could push cloud services to scan encrypted files.
- In Europe, the Commission designated AWS and Azure as gatekeepers under the Digital Markets Act.

Sources:
- [Microsoft: AI safety can't wait (Microsoft On the Issues)](https://blogs.microsoft.com/blog/2026/12/08/ai-safety-cant-wait/)
- [Microsoft's urgent AI warning (Fast Company)](https://www.fastcompany.com/91655067/microsoft-just-issued-an-urgent-warning-about-ai-it-says-were-running-out-of-time)
- [AI labs and loosely secured offices (Axios)](https://www.axios.com/2026/12/10/ai-nsa-safety-offices)
- [UK AISI draft frontier AI best practices](https://www.aisi.gov.uk/blog/towards-safer-frontier-ai-development-our-first-technical-best-practices)
- [Hawley data centre moratorium bill (TechCrunch)](https://techcrunch.com/2026/12/09/senator-hawley-introduces-a-data-center-moratorium-bill-the-first-from-a-republican/)
- [Export controls fast-tracked in defence bill (Bloomberg)](https://www.bloomberg.com/news/articles/2026-12-09/new-export-controls-put-on-fast-track-after-jensen-huang-hearing)
- [EU designates AWS and Azure as gatekeepers (Bloomberg)](https://www.bloomberg.com/news/articles/2026-12-08/microsoft-amazon-cloud-units-hit-by-eu-s-big-tech-rules)

## 5. Other tech news worth a minute

- **Nvidia under scrutiny.** A delayed quarterly filing disclosed investigations by the SEC, DOJ, Commerce Department and state authorities. Jensen Huang told the House Intelligence Committee his conduct "reflected poor judgment", and his salary has been cut to $1 through fiscal 2028.
- **Data centre pressure.** Nscale paused construction of a West Virginia campus meant to support Anthropic. In India, local protests are putting more than $200 billion of planned data centre investment at risk. Samsung agreed to buy cooling maker Modexus for about $14.5 billion.
- **Money for AI.** DeepSeek is reportedly aiming for a valuation of about $250 billion in a Shanghai listing. Exa, which builds search for AI agents, raised $500 million at a $7 billion valuation.
- **AI that does useful work.** A Nature Medicine study found physicians using the open-source RaDaR model were 21.4 percentage points more accurate on rare disease diagnosis than those using web search alone. OpenAI and Mazda reported a simulated 9.3% drag reduction on a CX-5 design using teams of AI agents. Both are research results, not products in use.
- **Copyright.** The New York Times sued SpaceXSI, alleging its articles were used without permission to build Grok.

Sources:
- [Nvidia files delayed 10-Q (CNBC)](https://www.cnbc.com/2026/12/09/nvidia-files-delayed-10-q-after-jensen-huang-return.html)
- [Jensen Huang on Capitol Hill (CNBC)](https://www.cnbc.com/2026/12/10/nvidia-jensen-huang-capitol-hill-classified.html)
- [Nvidia cuts Huang's salary to $1 (TechCrunch)](https://techcrunch.com/2026/12/09/nvidia-has-reduced-jensen-huangs-salary-to-1/)
- [Nscale pauses Anthropic data centre (Bloomberg)](https://www.bloomberg.com/news/articles/2026-12-09/nscale-pauses-construction-of-a-major-data-center-for-anthropic)
- [India data centre protests (Bloomberg)](https://www.bloomberg.com/news/features/2026-12-11/budding-protests-risk-india-s-shot-at-being-ai-data-center-giant)
- [Samsung to buy Modexus (Bloomberg)](https://www.bloomberg.com/news/articles/2026-12-08/samsung-to-buy-modexus-for-14-5-billion-in-data-center-push)
- [DeepSeek IPO valuation (Reuters)](https://www.reuters.com/world/china/deepseek-weighs-250-billion-ipo-valuation-filing-by-early-february-people-say-2026-12-10/)
- [Exa raises $500M (TechCrunch)](https://techcrunch.com/2026/12/09/ai-search-startup-exa-raises-500m-at-7b-valuation-a-3x-bump-in-7-months/)
- [RaDaR rare disease study (Nature Medicine)](https://www.nature.com/articles/s41591-026-04765-0)
- [OpenAI and Mazda automotive design](https://openai.com/index/mazda-openai-automotive-design-astra/)
- [NYT sues SpaceXSI over Grok (New York Times)](https://www.nytimes.com/2026/12/08/business/media/spacex-ai-new-york-times.html)

## Why this week matters

For years, the case for post-quantum migration rested on a future machine that might or might not arrive on schedule. This week the pressure came from somewhere else: AI models doing cryptanalysis. Nobody has shown a practical attack, and officials are careful to say there is no immediate threat. But Chrome has set a date, the NSA has set an expectation, and large providers have moved their plans forward by years. At the same time, the patch list shows that attackers are moving faster on ordinary bugs, sometimes within a day of a fix. The common thread is speed, and the organisations that do well next year will be the ones that already know what software and cryptography they run.


## A note before you act on any of this

Several details are still unclear, including which algorithm the AI findings affect and how Chrome will handle enterprise exceptions. I will update next week as more is published. If you spot an error, reply to this email and I will correct it.

If this was useful, forward it to whoever owns your certificates or your firewall patching. They will probably want to know about March.
