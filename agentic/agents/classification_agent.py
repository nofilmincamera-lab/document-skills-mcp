"""
Classification Agent - Fast document categorization
Uses gpt-oss:120b-analytics for classification tasks
"""

import requests
import json
from typing import Dict, List
from pathlib import Path
import asyncio


class ClassificationAgent:
    """
    Fast document classification agent
    Routes documents to appropriate processing pipelines
    """

    def __init__(self, model="gpt-oss:120b-analytics", ollama_url="http://localhost:11434"):
        self.model = model
        self.ollama_url = ollama_url

        self.categories = [
            "EverSuite",
            "RPA",
            "Project Plan",
            "Executive Summary",
            "Solution Overview",
            "Compliance/Security",
            "Case Study",
            "Operational Details",
            "Technology Stack",
            "Other"
        ]

    async def classify_async(self, document: Path) -> Dict:
        """Async document classification"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.classify, document)

    def classify(self, document: Path) -> Dict:
        """
        Classify document into business categories
        Optimized for speed with reduced context window
        """

        prompt = f"""Classify document: {document.name}

Categories: {', '.join(self.categories)}

Return JSON ONLY:
{{"category": "...", "confidence": 1-10, "keywords": ["..."]}}"""

        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_ctx": 1024,  # Reduced for speed
                        "num_predict": 128  # Limited output
                    }
                },
                timeout=180
            )

            if response.status_code == 200:
                result = response.json().get('response', '{}')

                # Extract JSON
                start_idx = result.find('{')
                end_idx = result.rfind('}') + 1
                if start_idx >= 0 and end_idx > start_idx:
                    json_str = result[start_idx:end_idx]
                    classification = json.loads(json_str)

                    return {
                        "success": True,
                        "document": document.name,
                        "classification": classification,
                        "agent": "ClassificationAgent",
                        "model": self.model
                    }

        except Exception as e:
            pass

        # Fallback
        return {
            "success": False,
            "document": document.name,
            "error": "Classification failed",
            "agent": "ClassificationAgent"
        }

    async def classify_batch(self, documents: List[Path], max_concurrent=3) -> List[Dict]:
        """
        Classify multiple documents with controlled concurrency
        Uses asyncio for I/O parallelism
        """

        semaphore = asyncio.Semaphore(max_concurrent)

        async def classify_with_limit(doc):
            async with semaphore:
                return await self.classify_async(doc)

        tasks = [classify_with_limit(doc) for doc in documents]
        results = await asyncio.gather(*tasks)

        return results
