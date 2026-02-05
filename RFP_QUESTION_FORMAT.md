# RFP Question Format

**Source**: Visa RFP Q&A Complete Dataset
**Purpose**: Standard format for responding to RFP questions
**Updated**: 2026-02-05

## Format Structure

When responding to RFP questions, use this three-part format:

### 1. **instruction** (The Question)
The RFP question being asked - this is the core question from the client.

### 2. **input** (Context/Requirements)
Additional context, constraints, or specific requirements. May include:
- Geographic regions required
- Languages needed
- Technical specifications
- Compliance requirements
- Service level expectations

### 3. **output** (The Answer)
Comprehensive, data-driven answer that includes:
- Specific numbers (e.g., "100+ delivery locations", "150,000+ associates")
- Geographic breakdowns with details
- Capability statements with evidence
- Technical specifications
- Compliance confirmations
- Examples where relevant

## Answer Guidelines

**Foundever RFP Response Best Practices**:

1. **Lead with Scale**: Start with high-level numbers
   - "Foundever operates 100+ delivery locations across 45+ countries with 150,000+ associates"

2. **Regional Breakdown**: Organize by geography
   - AMERICAS (57K+ associates): [details]
   - EMEA (49K+ associates): [details]
   - APAC (42K+ associates): [details]

3. **Specific Site Information**: Include city names, seat counts
   - "Philippines (18 locations including Manila, Cebu, Baguio) with 30,000+ seats"

4. **Language Coverage**: Be comprehensive
   - List all supported languages by site
   - Include native speakers where applicable

5. **Security/Compliance**: Detail security measures
   - "All WFH agents meet Visa's security requirements: disabled copy/paste, no personal devices..."

6. **Operating Models**: Specify capabilities
   - In-center, Work-From-Home, Hybrid
   - Percentage breakdowns (e.g., "50% WFH agents")

## Example: Applying the Format

**Question (instruction)**:
"Provide a detailed breakdown of all available delivery sites by region for Visa's outbound calling program."

**Context (input)**:
"Regions: North America, Latin America, Europe, APAC, Middle East"

**Answer (output)**:
"Foundever operates 100+ delivery locations across 45+ countries with 150,000+ associates. For Visa's multilingual outbound program:

AMERICAS (57K+ associates): USA sites in DeLand FL, Fayetteville NC, Fort Smith AR, Knoxville TN, Las Vegas NV, and Virtual supporting English/Spanish/French; Mexico City and Monterrey supporting English/Spanish/Portuguese; Brazil (Curitiba, São Paulo) with 2,300+ seats supporting Portuguese/English/Spanish/French/German/Italian/Japanese.

EMEA (49K+ associates): 19 European countries including Bulgaria, Romania, Cyprus; Egypt (Cairo) with 1,500+ seats; Morocco (Casablanca, Fes, Rabat).

APAC (42K+ associates): Philippines (18 locations including Manila, Cebu, Baguio) with 30,000+ seats; India (Chennai, Gurugram, Hyderabad, Mumbai) with 8,000+ seats; Malaysia (Kuala Lumpur) with 100+ seats; Australia (Gold Coast, Hunter Valley)."

## Usage Instructions

**When Generating RFP Responses**:

1. Parse the question to identify:
   - Core question (instruction)
   - Additional requirements (input)
   - Required detail level

2. Structure answer to include:
   - Opening statement with scale/capability
   - Geographic/functional breakdown
   - Specific examples with numbers
   - Compliance/security details
   - Closing statement reinforcing capability

3. Use data from:
   - `visa_rfp_qa_complete.xlsx` (20 reference Q&A pairs)
   - Foundever capabilities database
   - Client-specific requirements

4. Maintain consistency:
   - Use same terminology across answers
   - Keep number formats consistent (e.g., "100+" vs "100+")
   - Reference same sites/capabilities

## Key Data Points from Visa RFP

**Global Presence**:
- 100+ delivery locations
- 45+ countries
- 150,000+ associates

**Regional Breakdown**:
- AMERICAS: 57K+ associates
- EMEA: 49K+ associates
- APAC: 42K+ associates

**Top Sites**:
- Philippines: 30,000+ seats (18 locations)
- India: 8,000+ seats (4 locations)
- Brazil: 2,300+ seats
- Egypt (Cairo): 1,500+ seats

**Languages**:
- 60+ languages supported globally
- Core: English, Spanish, French, Portuguese, German, Italian, Arabic, Japanese
- Regional: Albanian, Belarusian, Bosnian, Bulgarian, Croatian, Czech, Danish, Dutch, Estonian, Finnish, Greek, Hebrew, Hungarian, Korean, Latvian, Lithuanian, Macedonian, Mandarin, Norwegian, Polish, Romanian, Russian, Serbian, Slovakian, Swedish, Turkish, Ukrainian, Vietnamese, Thai, Hindi

**Operating Models**:
- In-center
- Work-From-Home (WFH)
- Hybrid
- Recommended: 50% WFH for outbound campaigns

**Security Features** (WFH):
- Disabled copy/paste
- No personal devices
- Disabled internet access
- Disabled print functionality
- Genesys IWS softphones
- Secure Area Zone (SAZ) available

## Reference Dataset

**Full Q&A Dataset**: `/home/willard/document_skills_mcp/data/visa_rfp_qa_complete.xlsx`

Contains 20 complete question-answer pairs covering:
1. Delivery sites by region
2. Multilingual operations
3. Operating models
4. Technology platforms
5. Security measures
6. Quality assurance
7. Reporting capabilities
8. Compliance certifications
9. Training programs
10. Performance metrics
11. Disaster recovery
12. Scalability
13. Client references
14. Transition planning
15. Pricing models
16. Contract terms
17. Innovation capabilities
18. Cultural competency
19. Industry expertise
20. Partnership approach

## Integration with Document Skills MCP

This format is used by:
- RFP question answering agents
- Proposal generation system
- Client response automation
- Knowledge base queries

**To apply this format programmatically**:
```python
from templating_system.rfp import RFPQuestionFormatter

formatter = RFPQuestionFormatter()
response = formatter.format_answer(
    instruction="Your RFP question here",
    input="Additional context",
    reference_data=visa_qa_dataset
)
```

---

**IMPORTANT**: When responding to any RFP questions in this system, ALWAYS use this format structure and reference the Visa Q&A dataset for consistency and accuracy.
