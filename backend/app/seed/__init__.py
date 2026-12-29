"""Deterministic seed data for the application's knowledge releases."""

from app.seed.knowledge import seed_knowledge
from app.seed.cultural_knowledge_001 import seed_cultural_knowledge_001
from app.seed.cultural_batch_01a import seed_cultural_batch_01a
from app.seed.cultural_batch_02b import seed_cultural_batch_02b
from app.seed.cultural_batch_03b import seed_cultural_batch_03b
from app.seed.cultural_batch_04b import seed_cultural_batch_04b
from app.seed.cultural_batch_05b import seed_cultural_batch_05b

__all__ = ["seed_knowledge", "seed_cultural_knowledge_001", "seed_cultural_batch_01a", "seed_cultural_batch_02b", "seed_cultural_batch_03b", "seed_cultural_batch_04b", "seed_cultural_batch_05b"]
