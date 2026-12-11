# Implementation Plan — Social Nexa (22 Stages)

| Stage | Title | Objective | Status |
|---|---|---|---|
| 01 | Project Foundation & Environment Setup | Establish Python/PySide6 environment, entry point, config, logging, paths, tests, and docs | Completed (v0.1.0) |
| 02 | Desktop UI & Navigation System | Build dark neon-lime theme, reusable components, persistent sidebar, and 10 screen shells | Completed (v0.2.0) |
| 03 | Database & Persistence Layer | Implement SQLite connection, migrations (`0001`–`0002`), models, repositories, and unified ConfigManager sync | Completed (v0.3.1) |
| 04 | Browser Automation Core | Establish Playwright Chrome detection, isolated profile locking, lifecycle state machine, and health checks | Completed (v0.4.0) |
| 05 | Facebook Account & Page Connection | Implement interactive Chrome Facebook login, session verification, Page discovery/fallback, and SQLite persistence | Completed (v0.5.0) |
| 06 | Secure Credential & Secret Store | Add encrypted/OS-keyring secret storage for tokens and API keys | Planned |
| 07 | Global Trend Discovery | Fetch and normalize global trending topics | Planned |
| 08 | Indian Trend Discovery | Fetch and normalize India-specific trending topics | Planned |
| 09 | Trend Filtering & Deduplication | Rank, filter, and deduplicate discovered trends | Planned |
| 10 | Ollama Local AI Integration | Connect local Ollama models for offline content generation | Planned |
| 11 | Cloud AI Fallback Integration | Add configurable cloud AI provider fallback when local AI is unavailable | Planned |
| 12 | AI Content Generation Engine | Generate captions, hashtags, and post drafts from trends | Planned |
| 13 | Media Folder Automation | Watch and index local `media/` image and video folders | Planned |
| 14 | AI Image Generation & Processing | Generate/prepare visual assets for posts | Planned |
| 15 | Shared Publishing Queue | Manage draft, approved, and queued posts across sources | Planned |
| 16 | Automated Scheduler | Schedule and dispatch queued posts on configured intervals | Planned |
| 17 | Publishing Safety Controls | Enforce rate limits, quiet hours, dry-run mode, and approval gates | Planned |
| 18 | Facebook Publishing Execution | Publish text, image, and video posts to connected Pages | Planned |
| 19 | Analytics & Post Tracking | Track published post status, history, and engagement metrics | Planned |
| 20 | Notifications & Telegram Integration | Send status alerts and summaries via Telegram | Planned |
| 21 | Backup, Restore & Diagnostics | Automate `backups/` snapshots, health checks, and log export | Planned |
| 22 | Packaging & Release Hardening | Build Windows installer/executable and finalize release QA | Planned |
