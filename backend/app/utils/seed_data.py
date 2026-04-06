"""
seed_data.py — Run ONCE to create sample enterprise documents and index them.
This seeds the Azure AI Search index with realistic HCLTech policy docs.

Usage:
    cd <project-root>
    python seed_data.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SAMPLE_DIR = "./data/sample"
os.makedirs(SAMPLE_DIR, exist_ok=True)

DOCUMENTS = {
    "remote_work_policy.txt": """REMOTE WORK POLICY — HCLTech
Policy ID: HR-POL-2024-007 | Effective: January 1, 2024 | Version: 3.0

1. PURPOSE
This policy establishes guidelines for employees working remotely to ensure
productivity, data security, and team collaboration are maintained.

2. ELIGIBILITY
- Permanent employees with > 6 months tenure are eligible.
- Probationary and contract staff require explicit manager + HR approval.
- Roles requiring physical presence (lab, manufacturing, client-site) are excluded.

3. REMOTE WORK ALLOWANCE
- Standard: Up to 2 days per week remote.
- Enhanced (senior staff / performers): Up to 3 days with manager approval.
- Full remote: Only for pre-approved roles; requires VP-level sign-off.

4. APPROVAL PROCESS
Submit request via HR Portal (hr.hcltech.com) at least 24 hours in advance.
Manager must approve before 5:00 PM the prior business day.
Emergency approvals: contact your manager directly within 2 hours.

5. EQUIPMENT AND CONNECTIVITY
- HCLTech provides: laptop, VPN token, headset.
- Employee responsibility: stable broadband (min 20 Mbps), ergonomic workspace.
- Personal devices prohibited for accessing confidential systems.

6. SECURITY REQUIREMENTS
- Always use GlobalProtect VPN when off-network.
- Lock screen when stepping away (Win+L / Cmd+Ctrl+Q).
- Never access CONFIDENTIAL data on public Wi-Fi without VPN.

7. PERFORMANCE AND AVAILABILITY
- Core availability hours: 10:00 AM – 4:00 PM local time.
- Mandatory: Daily standup attendance regardless of location.
- Response time SLA: Reply to messages within 2 hours during core hours.

Contact: remote-work@hcltech.com | HR Helpline: 1800-HCL-HRZZ
""",

    "leave_policy.txt": """LEAVE POLICY — HCLTech Global
Policy ID: HR-POL-2024-001 | Effective: April 1, 2024 | Version: 5.2

ANNUAL EARNED LEAVE (EL)
- Full-time permanent employees: 15 days per calendar year.
- Accrual: 1.25 days per month from date of joining.
- Carry-forward: Maximum 5 unused days to next calendar year.
- Encashment: Up to 10 days at year-end with manager approval.
- Application: Via HR Portal, minimum 7 days advance notice for planned leave.

SICK LEAVE (SL)
- Entitlement: 10 days per year, non-accruing.
- Medical certificate required for absences > 3 consecutive days.
- Sick leave during probation: 5 days only.

CASUAL LEAVE (CL)
- Entitlement: 7 days per year, non-accruing.
- Maximum 3 consecutive days; not combinable with annual leave.
- Application: Day-of notification to manager via email or HR Portal.

MATERNITY LEAVE
- Primary caregiver: 26 weeks fully paid.
- Eligibility: Minimum 80 days of continuous employment.
- Adoption: 12 weeks from date of adoption.

PATERNITY / PARTNER LEAVE
- 10 working days paid leave.
- Must be taken within 3 months of birth/adoption.
- Application: 30 days prior notice preferred.

BEREAVEMENT LEAVE
- Immediate family (spouse, parent, child, sibling): 3 paid days.
- Extended family (in-laws, grandparents): 1 paid day.
- Additional unpaid leave may be granted at manager discretion.

LEAVE WITHOUT PAY (LWP)
- Approved for personal reasons after all paid leave is exhausted.
- Deducted from salary at per-day rate.

HR Portal: hr.hcltech.com/leave | Queries: hr.support@hcltech.com
""",

    "it_security_guidelines.txt": """IT SECURITY & COMPLIANCE GUIDELINES — HCLTech
Policy ID: IT-SEC-2024-003 | Effective: March 2024 | Mandatory for all staff

1. PASSWORD POLICY
- Minimum 14 characters. Must contain: uppercase, lowercase, numbers, symbol.
- Change every 90 days. No reuse of last 12 passwords.
- Use approved password manager: CyberArk (enterprise) or LastPass (personal).
- MFA mandatory for all corporate applications.

2. DEVICE SECURITY
- Auto-lock: Screen lock after 5 minutes idle.
- Encryption: BitLocker (Windows) or FileVault (Mac) must be enabled.
- Antivirus: CrowdStrike Falcon must be running at all times.
- Patching: OS and software updates within 72 hours of release.

3. DATA CLASSIFICATION
RESTRICTED (Red): PII, financials, IP, source code — never email, store locally, or share externally.
CONFIDENTIAL (Amber): Client data, HR records, contracts — internal use only with need-to-know access.
INTERNAL (Yellow): Policies, process docs — share within HCLTech only.
PUBLIC (Green): Marketing, press releases — safe to share externally.

4. VPN & NETWORK
- GlobalProtect VPN required for all off-campus system access.
- Public Wi-Fi without VPN: prohibited for CONFIDENTIAL/RESTRICTED data.
- Personal hotspot: permitted with VPN.

5. CLOUD & STORAGE
- Approved: OneDrive for Business, SharePoint, Azure Storage.
- Prohibited: Personal Google Drive, Dropbox, iCloud for work files.
- Shadow IT strictly prohibited.

6. INCIDENT REPORTING
- Report within 1 HOUR of discovery to: security@hcltech.com
- Security hotline: +91-1800-HCL-SECURE (24x7)
- Do NOT attempt to resolve incidents independently.
- Suspected phishing: Forward to phishing@hcltech.com, then delete.

Non-compliance may result in disciplinary action including termination.
""",

    "onboarding_guide.txt": """NEW EMPLOYEE ONBOARDING GUIDE — HCLTech
Version 4.1 | People & Culture Team | hcltech.com/onboarding

=== WEEK 1: YOUR FIRST STEPS ===

DAY 1 — Arrival
□ Collect HCLTech ID badge from Security Desk (Ground Floor, Building A)
□ Collect laptop from IT Helpdesk (Floor 2, IT Zone) — bring joining letter
□ Sign IT Assets Receipt form
□ Attend New Hire Welcome Session (10:00 AM, Board Room 3A)
□ Meet your assigned Buddy (intro email sent before Day 1)
□ Complete Workday profile setup (photo, contact details, emergency contact)

DAY 2-3 — Systems Setup
□ Set up MFA for all corporate accounts (guide: IT Portal)
□ Install GlobalProtect VPN + CrowdStrike Falcon (IT Portal)
□ Configure corporate email (Outlook) and Teams
□ Request access to relevant SharePoint sites via IT Service Desk
□ Complete mandatory Cyber Security Awareness Training (HCL Academy — 2 hrs)
□ Complete Code of Conduct certification (HCL Academy — 1 hr)

DAY 4-5 — Getting Acquainted
□ 1:1 with your direct manager: align on 30/60/90 day goals
□ Team introduction session
□ Review team's Confluence space and project documentation
□ Shadow a colleague on their current work

=== WEEK 2: LEARNING THE ROPES ===
□ Complete department-specific technical onboarding modules
□ Set up development environment (Technical team: see Dev Setup Guide)
□ Attend all sprint ceremonies (standup, planning if applicable)
□ Read the Architecture Overview document (SharePoint: Tech Docs)
□ Complete all remaining mandatory compliance certifications

=== MONTH 1: CONTRIBUTING ===
□ Own your first independent task or story
□ Participate in code review (give + receive)
□ Complete 30-day feedback form (HR Portal)
□ Schedule 1:1 with skip-level manager
□ Attend All Hands / Town Hall (first available)
□ Nominate yourself for relevant CoP (Community of Practice)

=== KEY CONTACTS ===
IT Help Desk   : helpdesk@hcltech.com | Ext. 4357 | 9AM-6PM Mon-Fri
HR Support     : hr.support@hcltech.com | Ext. 4100
Security Team  : security@hcltech.com | Ext. 9999 (24x7)
Payroll        : payroll@hcltech.com
Facilities     : facilities@hcltech.com | Ext. 4200
""",

    "code_review_guidelines.txt": """CODE REVIEW GUIDELINES — HCLTech Engineering Excellence
Version 2.3 | Engineering Excellence Team | Last Updated: Feb 2024

PURPOSE
Code reviews ensure code quality, knowledge transfer, security compliance,
and adherence to HCLTech's engineering standards across all projects.

PROCESS OVERVIEW
Every pull/merge request (PR/MR) requires:
  - Minimum 2 peer approvals (1 must be from senior dev for production code)
  - All automated checks passing: unit tests, lint, security scan, coverage
  - Product Owner approval if UI/API surface changes
  - Tech Lead sign-off for architecture changes

AUTHOR RESPONSIBILITIES
Before opening a PR:
  □ Self-review your own diff line by line
  □ PR size: Keep < 400 lines changed. Large changes = multiple PRs.
  □ Write a clear PR description:
      - "What": What was changed?
      - "Why": Why is this change needed?
      - "How to test": Steps to verify the change
  □ Link to Jira/ADO ticket in PR description
  □ Add screenshots for UI changes
  □ Respond to all reviewer comments within 24 business hours

REVIEWER RESPONSIBILITIES
  □ Complete review within 1 business day of assignment
  □ Use comment labels: [nit] minor style, [suggestion] optional, [blocker] must fix
  □ Suggest alternatives, not just problems
  □ Approve explicitly once all blockers resolved

CODING STANDARDS
Python:
  - PEP-8 compliance (enforced by flake8/black in CI)
  - Type hints required for all public functions
  - Docstrings on all public classes and methods
  - f-strings preferred over .format()

JavaScript/TypeScript:
  - ESLint + Prettier (config in repo root)
  - TypeScript strict mode required for new files
  - Async/await preferred over .then() chains

Tests:
  - Minimum 80% coverage for new code (enforced by CI gate)
  - Unit tests required for all business logic
  - Integration tests for API endpoints

AUTOMATED GATES (all must pass before merge)
  ✅ Unit tests (pytest / jest)
  ✅ Lint (flake8 / ESLint)
  ✅ Security scan (Snyk / Checkmarx)
  ✅ Code coverage ≥ 80%
  ✅ SonarQube quality gate

Questions: engineering-excellence@hcltech.com
""",

    "azure_ai_foundry_guide.txt": """AZURE AI FOUNDRY — HCLTech Developer Guide
Knowledge Base: Technical Documentation | AI Center of Excellence

OVERVIEW
Azure AI Foundry (formerly Azure AI Studio) is HCLTech's platform for building,
evaluating, and deploying AI applications. All AI projects should use Foundry
for standardized MLOps and governance.

GETTING STARTED

1. Access
   Portal: ai.azure.com
   Request access via IT Portal → "AI Foundry Access Request"
   Project creation requires: Manager approval + AI CoE sign-off

2. Creating a Project
   az ml workspace create \
     --name my-ai-project \
     --resource-group rg-myteam \
     --location eastus

3. Using Azure OpenAI in Foundry
   from azure.ai.ml import MLClient
   from azure.identity import DefaultAzureCredential

   ml_client = MLClient(
     DefaultAzureCredential(),
     subscription_id="YOUR_SUBSCRIPTION",
     resource_group_name="YOUR_RG",
     workspace_name="YOUR_WORKSPACE"
   )

PROMPT FLOW
Foundry's Prompt Flow enables:
  - Visual orchestration of LLM chains
  - Built-in evaluation metrics (groundedness, relevance, coherence)
  - A/B testing of prompts
  - Deployment to managed endpoints

RESPONSIBLE AI REQUIREMENTS
All AI applications deployed via Foundry must:
  □ Pass RAI (Responsible AI) impact assessment
  □ Enable content filtering (Azure AI Content Safety)
  □ Include human-in-the-loop for high-stakes decisions
  □ Document model card and data lineage
  □ Obtain AI Governance Board approval for external-facing apps

ENTERPRISE CONNECTORS
Pre-configured connectors available in HCLTech Foundry:
  - SharePoint / Teams (via Microsoft Graph)
  - Outlook (email search and summarization)
  - ServiceNow (IT ticket knowledge)
  - Jira / Azure DevOps (project knowledge)
  - Confluence (wiki and documentation)

SUPPORT
AI CoE Slack: #ai-center-of-excellence
Documentation: confluence.hcltech.com/ai-foundry
Support: ai-support@hcltech.com
"""
}


def main():
    print("📝 Creating sample HCLTech policy documents...")
    paths = []
    for filename, content in DOCUMENTS.items():
        path = os.path.join(SAMPLE_DIR, filename)
        with open(path, "w") as f:
            f.write(content)
        paths.append(path)
        print(f"  ✅ {filename}")

    print(f"\n🔄 Indexing {len(paths)} documents into Azure AI Search...")

    from backend.knowledge.ingestion import ingest_file
    total = 0
    for path in paths:
        count = ingest_file(path, source_type="Upload")
        total += count
        print(f"  ✅ {os.path.basename(path)}: {count} chunks indexed")

    print(f"\n🎉 Done! {total} total chunks in Azure AI Search.")
    print("   Your knowledge base is ready.")
    print("   Start the backend: uvicorn backend.main:app --reload --port 8000")


if __name__ == "__main__":
    main()
