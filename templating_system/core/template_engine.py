"""
Template Engine for Variable Tag System

Implements Handlebars-style template processing with variable substitution,
conditionals, and loops for dynamic slide generation.
"""

import re
from typing import Dict, Any, List, Union, Optional


class TemplateEngine:
    """Variable tag processor for slide templates."""

    # Regex patterns
    VARIABLE_PATTERN = r'\{\{([^}#/]+?)\}\}'
    CONDITIONAL_PATTERN = r'\{\{#if\s+([^}]+?)\}\}(.*?)\{\{/if\}\}'
    CONDITIONAL_WITH_ELSE_PATTERN = r'\{\{#if\s+([^}]+?)\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}'
    LOOP_PATTERN = r'\{\{#each\s+([^}]+?)\}\}(.*?)\{\{/each\}\}'
    WITH_PATTERN = r'\{\{#with\s+([^}]+?)\}\}(.*?)\{\{/with\}\}'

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

        # Process structures from outside-in: with blocks, then loops/conditionals
        # Loops and conditionals handle their own nested processing recursively
        result = self._process_with_blocks(template)
        result = self._process_loops(result)  # Loops MUST be processed before conditionals
        result = self._process_conditionals(result)  # to avoid evaluating nested conditionals early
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
        """Process {{#if}}...{{else}}...{{/if}} blocks."""
        # First handle if-else blocks
        def replace_conditional_with_else(match):
            condition = match.group(1).strip()
            true_branch = match.group(2)
            false_branch = match.group(3)

            value = self._evaluate_condition(condition)
            return true_branch if value else false_branch

        # Process if-else first (more specific pattern)
        text = re.sub(
            self.CONDITIONAL_WITH_ELSE_PATTERN,
            replace_conditional_with_else,
            text,
            flags=re.DOTALL
        )

        # Then handle simple if blocks
        def replace_conditional(match):
            condition = match.group(1).strip()
            content = match.group(2)

            value = self._evaluate_condition(condition)
            return content if value else ""

        text = re.sub(
            self.CONDITIONAL_PATTERN,
            replace_conditional,
            text,
            flags=re.DOTALL
        )

        return text

    def _process_loops(self, text: str) -> str:
        """Process {{#each}}...{{/each}} blocks."""
        def replace_loop(match):
            array_name = match.group(1).strip()
            loop_body = match.group(2)

            array = self._get_nested_value(array_name)

            if not array or not isinstance(array, (list, tuple)):
                return ""

            result = []
            for item in array:
                # Save current context
                old_context = self.context

                # Create temporary context with current item merged in
                if isinstance(item, dict):
                    # Merge item properties into context
                    self.context = {**self.context, **item}
                    # Also set 'this' to point to the item
                    self.context['this'] = item
                else:
                    # For primitives, just set 'this'
                    self.context = {**self.context, 'this': item}

                # Process nested conditionals and loops with the item context
                item_text = self._process_conditionals(loop_body)
                item_text = self._process_loops(item_text)
                item_text = self._process_variables(item_text)

                # Restore context
                self.context = old_context

                result.append(item_text)

            return "".join(result)

        return re.sub(self.LOOP_PATTERN, replace_loop, text, flags=re.DOTALL)

    def _process_with_blocks(self, text: str) -> str:
        """Process {{#with}}...{{/with}} blocks."""
        def replace_with(match):
            object_name = match.group(1).strip()
            block_content = match.group(2)

            obj = self._get_nested_value(object_name)

            if not obj or not isinstance(obj, dict):
                return ""

            # Temporarily push the object into context for nested processing
            old_context = self.context
            self.context = {**self.context, **obj}

            # Process loops and conditionals within the with block
            result = self._process_conditionals(block_content)
            result = self._process_loops(result)
            result = self._process_variables(result)

            # Restore original context
            self.context = old_context

            return result

        return re.sub(self.WITH_PATTERN, replace_with, text, flags=re.DOTALL)

    def _replace_this_references(self, text: str, context: Dict[str, Any]) -> str:
        """Replace {{this.property}} references with values from context."""
        def replace_ref(match):
            ref = match.group(1).strip()

            # Handle {{this}} or {{this.property}}
            if ref == 'this':
                return str(context)
            elif ref.startswith('this.'):
                prop = ref[5:]  # Remove 'this.'
                value = self._get_nested_value_from_obj(prop, context)
                return str(value) if value is not None else "{{" + ref + "}}"
            else:
                # Not a this reference, try to get from context
                value = self._get_nested_value_from_obj(ref, context)
                return str(value) if value is not None else "{{" + ref + "}}"

        return re.sub(r'\{\{([^}]+?)\}\}', replace_ref, text)

    def _get_nested_value(self, path: str) -> Any:
        """Get value from nested object using dot notation."""
        return self._get_nested_value_from_obj(path, self.context)

    def _get_nested_value_from_obj(self, path: str, obj: Dict[str, Any]) -> Any:
        """Get value from a specific object using dot notation."""
        keys = path.split('.')
        value = obj

        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return None

            if value is None:
                return None

        return value

    def _evaluate_condition(self, condition: str) -> bool:
        """Evaluate a condition (variable name or expression)."""
        # For now, simple truthy evaluation
        value = self._get_nested_value(condition)

        # Evaluate truthiness
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, str):
            return len(value) > 0
        if isinstance(value, (list, dict)):
            return len(value) > 0

        return True


# Test the template engine
if __name__ == "__main__":
    engine = TemplateEngine()

    # Test 1: Basic variable substitution
    print("Test 1: Basic variable substitution")
    template1 = "Hello {{name}}, you have {{count}} messages."
    context1 = {'name': 'Alice', 'count': 5}
    result1 = engine.render(template1, context1)
    print(f"Result: {result1}")
    assert result1 == "Hello Alice, you have 5 messages."
    print("✓ Passed\n")

    # Test 2: Nested variable access
    print("Test 2: Nested variable access")
    template2 = "Client: {{claim.client.name}}, Domain: {{claim.solution_domain}}"
    context2 = {
        'claim': {
            'client': {'name': 'Bank 24'},
            'solution_domain': 'Collections'
        }
    }
    result2 = engine.render(template2, context2)
    print(f"Result: {result2}")
    assert result2 == "Client: Bank 24, Domain: Collections"
    print("✓ Passed\n")

    # Test 3: Conditional (if-only)
    print("Test 3: Conditional rendering (if-only)")
    template3 = """{{#if show_message}}
Message: {{message}}
{{/if}}"""
    context3a = {'show_message': True, 'message': 'Hello'}
    result3a = engine.render(template3, context3a)
    print(f"Result (show=True): {result3a}")
    assert 'Hello' in result3a

    context3b = {'show_message': False, 'message': 'Hello'}
    result3b = engine.render(template3, context3b)
    print(f"Result (show=False): {result3b}")
    assert 'Hello' not in result3b
    print("✓ Passed\n")

    # Test 4: Conditional with else
    print("Test 4: Conditional with else")
    template4 = """{{#if has_case_study}}
Case Study: {{case_study}}
{{else}}
No case study available
{{/if}}"""
    context4a = {'has_case_study': True, 'case_study': 'Bank success'}
    result4a = engine.render(template4, context4a)
    print(f"Result (has study): {result4a}")
    assert 'Bank success' in result4a

    context4b = {'has_case_study': False}
    result4b = engine.render(template4, context4b)
    print(f"Result (no study): {result4b}")
    assert 'No case study available' in result4b
    print("✓ Passed\n")

    # Test 5: Loop iteration
    print("Test 5: Loop iteration")
    template5 = """{{#each items}}
- {{this.name}}: {{this.value}}
{{/each}}"""
    context5 = {
        'items': [
            {'name': 'Cost Reduction', 'value': '40%'},
            {'name': 'Speed Increase', 'value': '68x'}
        ]
    }
    result5 = engine.render(template5, context5)
    print(f"Result: {result5}")
    assert 'Cost Reduction: 40%' in result5
    assert 'Speed Increase: 68x' in result5
    print("✓ Passed\n")

    # Test 6: With block
    print("Test 6: With block")
    template6 = """{{#with table_data}}
Headers: {{#each headers}}{{this}} {{/each}}
{{/with}}"""
    context6 = {
        'table_data': {
            'headers': ['Name', 'Value', 'Status']
        }
    }
    result6 = engine.render(template6, context6)
    print(f"Result: {result6}")
    assert 'Name' in result6 and 'Value' in result6 and 'Status' in result6
    print("✓ Passed\n")

    # Test 7: Nested conditionals and loops (simpler structure)
    print("Test 7: Nested loops and conditionals")
    template7 = """Regions:
{{#each regions}}
{{name}}: {{#if active}}Active{{else}}Inactive{{/if}}
{{/each}}"""
    context7 = {
        'regions': [
            {'name': 'North', 'active': True},
            {'name': 'South', 'active': False},
            {'name': 'East', 'active': True}
        ]
    }
    result7 = engine.render(template7, context7)
    print(f"Result: {result7}")
    assert 'North: Active' in result7
    assert 'South: Inactive' in result7
    assert 'East: Active' in result7
    print("✓ Passed\n")

    # Test 8: Pre-flattened data structure (workaround for deeply nested loops)
    print("Test 8: Bullet slide with pre-flattened structure")
    template8 = """Title: {{title}}

{{#each all_items}}
{{indent}}{{text}}
{{/each}}"""
    context8 = {
        'title': 'Key Benefits',
        'all_items': [
            {'indent': '• ', 'text': 'Cost Reduction'},
            {'indent': '  - ', 'text': '40% savings'},
            {'indent': '  - ', 'text': 'ROI in 12 months'},
            {'indent': '• ', 'text': 'Efficiency Gain'},
            {'indent': '  - ', 'text': '68x faster'},
            {'indent': '  - ', 'text': 'Automated workflow'}
        ]
    }
    result8 = engine.render(template8, context8)
    print(f"Result: {result8}")
    assert 'Key Benefits' in result8
    assert '40% savings' in result8
    assert '68x faster' in result8
    print("✓ Passed\n")
    print("Note: Deeply nested loops (loop within conditional within loop) are not "
          "supported by regex-based parser. Use pre-flattened data structures or upgrade "
          "to a proper template parser in the future.\n")

    print("All tests passed! ✓")
