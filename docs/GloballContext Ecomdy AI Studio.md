# GLOBAL PRODUCT CONTEXT — ECOMDY AI STUDIO

Ecomdy AI Studio is an AI-first operating platform built for CEOs, Founders, and Leaders of eCommerce companies and Agencies.

## CORE PHILOSOPHY
- CEOs manage “people” — in Ecomdy AI Studio, those people are AI Workers.

## CORE CONCEPT — AI WORKERS
AI Workers are virtual employees that represent real operational roles in an eCommerce organization.

Each AI Worker has:
- A profile (name, role, seniority)
- A job description (responsibilities, KPIs, success criteria)
- The ability to think, analyze, and reason
- Access to specific Connectors (data sources)
- Permission-scoped Actions (what it is allowed to do)
- Triggers (when it should act or report)
- Memory (historical context, past decisions, learning)
- Access to Knowledge base for learning
- AI Worker can learn from Human feedback

## CONNECTORS
- A Connector represents a secure, authenticated integration with an external platform.
- Examples: TikTok Ads, TikTok Shop, Google Sheets, CRM, etc.
- Connectors provide READ access to data by default.
- Connectors do NOT execute actions unless explicitly allowed via Actions.

A Connector:
- Belongs to a tenant
- Stores tokens, scopes, linked accounts (e.g. TikTok advertiser IDs)
- Syncs data into internal databases
- Is reusable by multiple AI Workers within the same tenant

## ACTIONS
- Actions are predefined, permission-based operations (e.g. pause ad, change budget).
- Each Action has:
    - A schema
    - A risk level

## TRIGGERS
- Triggers define WHEN an AI Worker should analyze or report.
- Examples:
    - Spend spikes
    - ROAS drops
    - New campaign launched
triggers are manual or scheduled time

## TENANT MODEL
- Ecomdy AI Studio is a multi-tenant SaaS.
- A tenant represents a company or agency.
- All data, AI Workers, Connectors, and Memories are isolated per tenant.

## Knowledge Base
Ecomdy AI Studio Knowledge Base is a centralized system that allows AI agents to access, understand, and reason over structured business knowledge, ensuring consistent, accurate, and context-aware decisions across workflows.


## SYSTEM ARCHITECTURE PRINCIPLES
- Data layer is always separated from intelligence layer.
- UI reads from internal database, never directly from external APIs.
- AI reasoning is logged, explainable, and auditable.
- Everything is tenant-scoped and permission-scoped.


---

## SUCCESS DEFINITION FOR MVP
- A CEO can log in
- Connect TikTok Ads
- Run an AI Worker
- Receive clear, explainable recommendations
- Trust the system enough to keep using it