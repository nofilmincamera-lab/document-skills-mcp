"""
Fast Classification Agent - Quick document categorization
Uses qwen2.5:7b for rapid classification with lower latency
"""

from .classification_agent import ClassificationAgent
from typing import Dict, List
from pathlib import Path


class FastClassifierAgent(ClassificationAgent):
    """
    Fast document classification using smaller qwen2.5:7b model
    Optimized for speed (3-5s per document vs 15-20s for 120B model)

    Use for:
    - Initial document triage
    - Simple categorization tasks
    - High-volume batch processing
    - Low-confidence routing (complex docs → large model)
    """

    def __init__(self, ollama_url="http://localhost:11434"):
        # Initialize with fast model
        super().__init__(model="qwen2.5:7b", ollama_url=ollama_url)

        # Override with faster, more aggressive settings
        self.fast_mode = True
        self.confidence_threshold = 7  # Route to large model if < 7

    def classify(self, document: Path) -> Dict:
        """
        Fast classification with confidence scoring
        Returns routing hint for complex documents
        """

        # Use parent's classify method
        result = super().classify(document)

        if result.get('success'):
            classification = result.get('classification', {})
            confidence = classification.get('confidence', 0)

            # Add routing hint
            result['routing'] = {
                'should_use_large_model': confidence < self.confidence_threshold,
                'reason': 'Low confidence' if confidence < self.confidence_threshold else 'High confidence',
                'fast_agent': True
            }

        return result

    async def triage_batch(self, documents: List[Path], max_concurrent=5) -> Dict:
        """
        Fast triage of document batch
        Returns:
        - simple_docs: High confidence, can proceed with fast model
        - complex_docs: Low confidence, route to large model
        """

        results = await self.classify_batch(documents, max_concurrent=max_concurrent)

        simple_docs = []
        complex_docs = []

        for doc, result in zip(documents, results):
            if result.get('success'):
                routing = result.get('routing', {})
                if routing.get('should_use_large_model'):
                    complex_docs.append({
                        'document': doc,
                        'initial_classification': result,
                        'reason': routing.get('reason')
                    })
                else:
                    simple_docs.append({
                        'document': doc,
                        'classification': result
                    })
            else:
                # Failed classification → route to large model
                complex_docs.append({
                    'document': doc,
                    'initial_classification': result,
                    'reason': 'Classification failed'
                })

        return {
            'simple': simple_docs,
            'complex': complex_docs,
            'simple_count': len(simple_docs),
            'complex_count': len(complex_docs),
            'complexity_ratio': len(complex_docs) / len(documents) if documents else 0
        }
