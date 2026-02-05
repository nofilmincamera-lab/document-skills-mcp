# Variable Tag System Specification

**Status**: Phase 2 - Core Feature  
**Priority**: High (Foundation for all strategies)  
**Version**: 1.0

---

## Overview

The Variable Tag System enables template-based slide generation with dynamic content substitution. Similar to mail merge or template engines, it allows defining slide templates with placeholders that get replaced with actual data at generation time.

### Purpose

- Enable reusable slide templates with variable placeholders
- Support complex data binding from claims database
- Allow conditional content inclusion
- Enable iteration over lists/collections
- Simplify variant creation and management

---

## Tag Syntax

### Basic Variable Tags

```
{{variable_name}}
```

**Examples**:
```
{{client_name}}
{{solution_domain}}
{{date}}
{{author}}
```

### Nested Variables (Dot Notation)

```
{{object.property}}
{{claim.client.name}}
```

**Examples**:
```
{{claim.metadata.solution_type}}
{{user.profile.department}}
{{metrics.cost_reduction.percentage}}
```

### Array Access

<!-- TODO: Array access not implemented in Phase 2 - use {{#each}} loops instead -->

```
{{array[0]}}              // Not supported yet
{{benefits[1].description}}  // Not supported yet
```

**Note**: Array indexing is not implemented in Phase 2. Use `{{#each}}` loops to iterate over arrays.

---

## Advanced Tags

<!-- TODO: Conditional and loop processing not fully implemented in Phase 2 code stub -->
**Implementation Status**: The `_process_conditionals` and `_process_loops` methods in the code are stubs (pass) and need full implementation.

### Conditional Blocks

```
{{#if variable}}
  Content shown if variable is truthy
{{/if}}

{{#if variable}}
  Content if true
{{else}}
  Content if false
{{/if}}
```

**Example**:
```
{{#if has_case_study}}
  ### Case Study Results
  {{case_study.summary}}
{{else}}
  ### Projected Benefits
  {{projected_benefits}}
{{/if}}
```

### Loops/Iteration

```
{{#each array}}
  • {{this.name}}: {{this.value}}
{{/each}}
```

**Example**:
```
{{#each benefits}}
  • {{this.title}}: {{this.description}}
{{/each}}
```

### With Context

```
{{#with object}}
  {{property1}}
  {{property2}}
{{/with}}
```

---

## Data Context Structure

### Standard Variables Available

```python
STANDARD_CONTEXT = {
    # Client Information
    'client_name': str,
    'client_industry': str,
    'client_size': str,  # 'Small', 'Medium', 'Large', 'Enterprise'
    
    # Solution Information
    'solution_domain': str,  # 'Collections', 'Customer Service', etc.
    'solution_type': str,    # 'Optimization', 'Transformation', etc.
    'solution_description': str,
    
    # Metadata
    'date': str,
    'author': str,
    'proposal_id': str,
    'version': str,
    'confidentiality': str,  # 'Public', 'Confidential', 'Highly Confidential'
    
    # Branding
    'logo_url': str,
    'theme': str,  # 'foundever', 'foundever_dark'
    'accent_color': str,
    
    # Content Arrays
    'benefits': List[Dict],     # [{'title': '...', 'description': '...'}]
    'metrics': List[Dict],      # [{'name': '...', 'value': '...', 'unit': '...'}]
    'case_studies': List[Dict],
    'team_members': List[Dict],
    
    # Conditionals
    'has_case_study': bool,
    'is_new_client': bool,
    'includes_pricing': bool,
}
```

---

## Implementation

### Template Engine Class

```python
import re
from typing import Dict, Any, List

class TemplateEngine:
    """Variable tag processor for slide templates."""
    
    # Regex patterns
    VARIABLE_PATTERN = r'\{\{([^}]+)\}\}'
    CONDITIONAL_PATTERN = r'\{\{#if\s+([^}]+)\}\}(.*?)\{\{/if\}\}'
    LOOP_PATTERN = r'\{\{#each\s+([^}]+)\}\}(.*?)\{\{/each\}\}'
    
    def __init__(self):
        self.context = {}
    
    def render(self, template: str, context: Dict[str, Any]) -> str:
        """
        Render template with context data.
        
        Args:
            template: Template string with variable tags
            context: Dictionary of variable values
            
        Returns:
            Rendered string with variables substituted
        """
        self.context = context
        
        # Process conditionals first
        result = self._process_conditionals(template)
        
        # Process loops
        result = self._process_loops(result)
        
        # Process simple variables
        result = self._process_variables(result)
        
        return result
    
    def _process_variables(self, text: str) -> str:
        """Replace {{variable}} tags."""
        def replace_var(match):
            var_name = match.group(1).strip()
            value = self._get_nested_value(var_name)
            return str(value) if value is not None else "{{" + var_name + "}}"

        return re.sub(self.VARIABLE_PATTERN, replace_var, text)
    
    def _process_conditionals(self, text: str) -> str:
        """Process {{#if}}...{{/if}} blocks."""
        # Implementation here
        pass
    
    def _process_loops(self, text: str) -> str:
        """Process {{#each}}...{{/each}} blocks."""
        # Implementation here
        pass
    
    def _get_nested_value(self, path: str) -> Any:
        """Get value from nested object using dot notation."""
        keys = path.split('.')
        value = self.context
        
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return None
            
            if value is None:
                return None
        
        return value
```

---

## Usage Examples

### Example 1: Title Slide Template

```python
TITLE_SLIDE_TEMPLATE = """
Title: {{client_name}} - {{solution_domain}} Solution
Subtitle: {{solution_type}} Proposal | {{date}}

{{#if is_confidential}}
CONFIDENTIAL - Do Not Distribute
{{/if}}

Prepared by: {{author}}
{{#if team_lead}}
Team Lead: {{team_lead.name}}
{{/if}}
"""

context = {
    'client_name': 'Bank 24',
    'solution_domain': 'Collections',
    'solution_type': 'AI-Powered Optimization',
    'date': '2026-02-05',
    'is_confidential': True,
    'author': 'Foundever Solutions Team'
}

engine = TemplateEngine()
result = engine.render(TITLE_SLIDE_TEMPLATE, context)
```

### Example 2: Bullet Slide with Loop

```python
BENEFITS_SLIDE_TEMPLATE = """
Title: Key Benefits

{{#each benefits}}
• {{this.title}}
  {{this.description}}
  Impact: {{this.impact}}
{{/each}}

{{#if has_roi_data}}
Expected ROI: {{roi.percentage}}% in {{roi.timeframe}}
{{/if}}
"""

context = {
    'benefits': [
        {
            'title': 'Cost Reduction',
            'description': 'Reduce operational costs through automation',
            'impact': '40% savings'
        },
        {
            'title': 'Efficiency Gain',
            'description': '68x faster claim processing',
            'impact': 'High'
        }
    ],
    'has_roi_data': True,
    'roi': {
        'percentage': 250,
        'timeframe': '12 months'
    }
}
```

---

## Integration with Strategies

### Modified Strategy Interface

```python
class SlideGenerationStrategy(ABC):
    """Base class with template support."""
    
    def __init__(self):
        self.template_engine = TemplateEngine()
        self.template_library = {}
    
    @abstractmethod
    def get_default_template(self, variant: str) -> str:
        """Return template string for variant."""
        pass
    
    def generate_from_template(
        self,
        template_name: str,
        context: Dict[str, Any],
        theme: Optional[Theme] = None
    ) -> SlideLayout:
        """
        Generate slide from named template.
        
        Args:
            template_name: Name of template to use
            context: Variable context
            theme: Optional theme override
            
        Returns:
            SlideLayout with rendered content
        """
        # Get template
        template = self.template_library.get(template_name) or self.get_default_template(template_name)
        
        # Render template
        rendered = self.template_engine.render(template, context)
        
        # Parse rendered content into IR
        layout = self._parse_to_ir(rendered, theme)
        
        return layout
```

---

## Template Library Storage

### File-Based Templates

```
templating_system/
└── templates/
    ├── title/
    │   ├── centered.tmpl
    │   ├── left_image.tmpl
    │   └── full_bg.tmpl
    ├── bullet/
    │   ├── standard.tmpl
    │   ├── two_column.tmpl
    │   └── numbered.tmpl
    └── custom/
        └── user_templates/
```

### Template File Format

```yaml
# title/centered.tmpl
---
name: Centered Title
variant: centered
category: title
author: Foundever
version: 1.0
---
{{! Template Metadata }}

Title: {{title}}
{{#if subtitle}}
Subtitle: {{subtitle}}
{{/if}}

{{#if logo_url}}
Logo: {{logo_url}}
{{/if}}

Date: {{date}}
{{#if author}}
Author: {{author}}
{{/if}}
```

---

## Database Integration

### Claims Context Builder

```python
class ClaimsContextBuilder:
    """Build template context from claims database."""
    
    def __init__(self, db_connection):
        self.db = db_connection
    
    def build_context(self, claim_id: str) -> Dict[str, Any]:
        """
        Build complete context from claim data.
        
        Args:
            claim_id: Claim identifier
            
        Returns:
            Dictionary ready for template rendering
        """
        claim = self.db.query(Claim).filter_by(id=claim_id).first()
        
        context = {
            'claim_id': claim.id,
            'client_name': claim.client_name,
            'solution_domain': claim.solution_domain,
            'solution_type': claim.solution_type,
            'date': claim.created_at.strftime('%Y-%m-%d'),
            
            # Extract benefits
            'benefits': self._extract_benefits(claim),
            
            # Extract metrics
            'metrics': self._extract_metrics(claim),
            
            # Conditionals
            'has_case_study': claim.case_study_id is not None,
            'is_new_client': claim.client.is_new,
            
            # ... more fields
        }
        
        return context
    
    def _extract_benefits(self, claim) -> List[Dict]:
        """Extract benefits from claim evidence."""
        # Parse JSON evidence, extract benefits
        pass
```

---

## Variable Tag Helpers

### Formatters

```python
# Built-in formatters
{{currency value}}           → $1,234.56
{{percent value}}            → 45%
{{date value format='%B %d, %Y'}}  → February 05, 2026
{{upper text}}               → UPPERCASE
{{lower text}}               → lowercase
{{title text}}               → Title Case
```

### Math Operations

```python
{{add value1 value2}}
{{subtract value1 value2}}
{{multiply value1 value2}}
{{divide value1 value2}}
{{round value decimals=2}}
```

### Comparisons

```python
{{#if (gt value 100)}}
  Value is greater than 100
{{/if}}

{{#if (eq status 'active')}}
  Status is active
{{/if}}
```

---

## Testing

```python
def test_variable_substitution():
    """Test basic variable substitution."""
    engine = TemplateEngine()
    
    template = "Hello {{name}}, you have {{count}} messages."
    context = {'name': 'Alice', 'count': 5}
    
    result = engine.render(template, context)
    assert result == "Hello Alice, you have 5 messages."


def test_conditional_rendering():
    """Test conditional blocks."""
    engine = TemplateEngine()
    
    template = """
    {{#if show_message}}
    Message: {{message}}
    {{/if}}
    """
    
    context = {'show_message': True, 'message': 'Hello'}
    result = engine.render(template, context)
    assert 'Hello' in result
    
    context = {'show_message': False, 'message': 'Hello'}
    result = engine.render(template, context)
    assert 'Hello' not in result


def test_loop_rendering():
    """Test loop iteration."""
    engine = TemplateEngine()
    
    template = """
    {{#each items}}
    - {{this.name}}: {{this.value}}
    {{/each}}
    """
    
    context = {
        'items': [
            {'name': 'A', 'value': 1},
            {'name': 'B', 'value': 2}
        ]
    }
    
    result = engine.render(template, context)
    assert 'A: 1' in result
    assert 'B: 2' in result
```

---

## Future Enhancements

1. **Template Inheritance**: Base templates with blocks
2. **Partials/Includes**: Reusable template fragments
3. **Custom Helpers**: User-defined template functions
4. **Template Validation**: Check for required variables
5. **Template Versioning**: Track template changes
6. **Visual Template Editor**: GUI for template creation
7. **Template Marketplace**: Share templates across organization

---

## Benefits

1. **Scalability**: Add new variants easily
2. **Maintainability**: Centralized template management
3. **Consistency**: Enforced structure across slides
4. **Flexibility**: Complex data binding without code changes
5. **Reusability**: Same template, different data
6. **Separation of Concerns**: Templates vs. logic

---

**Next Steps**: Integrate into all Phase 2 strategies  
**Implementation Priority**: High - Foundation for extensibility
