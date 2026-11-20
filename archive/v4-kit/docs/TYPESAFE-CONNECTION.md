# TypeSafe connection status — 2026-09-20

The user explicitly provided a key for TypeSafe use. The official Bearer-authenticated GET https://api.typesafe.ai/v1/models returned HTTP 200 and jev-latest / jev-preview. This establishes account authentication/model-list access only. No inference, client-data transfer, scraping, purchase, top-up or billing change occurred.

The key was used in process memory only and was not saved in this repository, a document, an environment file or the credential store. Automatic approval review rejected a proposed persistent DPAPI credential file because the current authorization covered use but not storage; the subsequent permitted one-time request did not persist the key. Future unattended integration still needs an explicitly authorized credential source. Do not reproduce the key in prompts or reports; because it appeared in chat, rotate it before a durable integration.

The official API uses POST /v1/systemone for structured Choice/Score/Noul evaluations. It consumes already-collected text or structured text records; it does not collect all social/ad-platform data. Current docs identify English as strongest and advise separate testing for CJK. No Traditional Chinese quality or cost benefit has been measured.

The official skill is a dormant catalog candidate, not installed. A future small evaluation should use public/synthetic labelled examples, include Traditional Chinese, log model/version and observed usage, and compare with existing models. Keep source collection and data rights separate from classification.

Sources: [quick start](https://docs.typesafe.ai/introduction/quickstart), [API](https://docs.typesafe.ai/api), [models, languages and pricing](https://docs.typesafe.ai/models), [agent skill](https://docs.typesafe.ai/agent-skill).
