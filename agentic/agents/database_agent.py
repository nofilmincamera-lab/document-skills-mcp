"""
Database Integration Agent - PostgreSQL + Qdrant
Handles Foundever solutions database and vector similarity search
"""

import psycopg2
from psycopg2 import pool
from typing import Dict, List, Optional
import json


class DatabaseIntegrationAgent:
    """
    Manages database connections with connection pooling
    Optimized queries for Foundever solutions
    """

    def __init__(self):
        self.pg_pool = None
        self.qdrant_available = False

        self._init_postgres_pool()

    def _init_postgres_pool(self):
        """Initialize PostgreSQL connection pool"""
        try:
            self.pg_pool = psycopg2.pool.SimpleConnectionPool(
                1, 10,  # min/max connections
                host="localhost",
                port=5432,
                database="bpo_enrichment",
                user="bpo_user",
                password="bpo_secure_password_2025"
            )
        except Exception as e:
            print(f"Warning: PostgreSQL connection pool init failed: {e}")

    def get_foundever_solutions(self, limit: Optional[int] = None) -> List[Dict]:
        """
        Retrieve Foundever solutions from database
        Uses connection pooling for efficiency
        """

        if not self.pg_pool:
            return []

        conn = None
        try:
            conn = self.pg_pool.getconn()
            cursor = conn.cursor()

            query = """
                SELECT provider_name as solution_name,
                       solution_name as description,
                       solution_type as category
                FROM gold_provider_solutions
                WHERE provider_name = 'Foundever' OR provider_name LIKE '%Foundever%'
                ORDER BY solution_name
            """

            if limit:
                query += f" LIMIT {limit}"

            cursor.execute(query)
            rows = cursor.fetchall()

            solutions = []
            for row in rows:
                solutions.append({
                    "solution_name": row[0],
                    "description": row[1],
                    "category": row[2]
                })

            cursor.close()
            return solutions

        except Exception as e:
            print(f"Database query error: {e}")
            return []

        finally:
            if conn:
                self.pg_pool.putconn(conn)

    def find_solutions_by_category(self, category: str) -> List[Dict]:
        """Find solutions matching a specific category"""

        if not self.pg_pool:
            return []

        conn = None
        try:
            conn = self.pg_pool.getconn()
            cursor = conn.cursor()

            query = """
                SELECT provider_name as solution_name,
                       solution_name as description
                FROM gold_provider_solutions
                WHERE (provider_name = 'Foundever' OR provider_name LIKE '%Foundever%')
                  AND solution_type = %s
                ORDER BY solution_name
            """

            cursor.execute(query, (category,))
            rows = cursor.fetchall()

            solutions = []
            for row in rows:
                solutions.append({
                    "solution_name": row[0],
                    "description": row[1],
                    "category": category
                })

            cursor.close()
            return solutions

        except Exception as e:
            print(f"Database query error: {e}")
            return []

        finally:
            if conn:
                self.pg_pool.putconn(conn)

    def batch_query_solutions(self, categories: List[str]) -> Dict[str, List[Dict]]:
        """
        Batch query for multiple categories
        More efficient than individual queries
        """

        if not self.pg_pool or not categories:
            return {}

        conn = None
        try:
            conn = self.pg_pool.getconn()
            cursor = conn.cursor()

            # Build parameterized query
            placeholders = ','.join(['%s'] * len(categories))
            query = f"""
                SELECT provider_name as solution_name,
                       solution_name as description,
                       solution_type as category
                FROM gold_provider_solutions
                WHERE (provider_name = 'Foundever' OR provider_name LIKE '%Foundever%')
                  AND solution_type IN ({placeholders})
                ORDER BY solution_type, solution_name
            """

            cursor.execute(query, categories)
            rows = cursor.fetchall()

            # Group by category
            results = {cat: [] for cat in categories}
            for row in rows:
                results[row[2]].append({
                    "solution_name": row[0],
                    "description": row[1],
                    "category": row[2]
                })

            cursor.close()
            return results

        except Exception as e:
            print(f"Batch query error: {e}")
            return {cat: [] for cat in categories}

        finally:
            if conn:
                self.pg_pool.putconn(conn)

    def __del__(self):
        """Cleanup connection pool"""
        if self.pg_pool:
            self.pg_pool.closeall()
