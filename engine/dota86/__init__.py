"""Motor de regras do Dota86 (M0). Python puro, sem dependências."""
from .catalog import Catalog, CatalogError, load_catalog
from .match import MatchResult, play_match
from .model import Hero, Item, ItemInstance, Lineup, Pro, Slot, Team

__all__ = ["Catalog", "CatalogError", "load_catalog", "MatchResult", "play_match",
           "Hero", "Item", "ItemInstance", "Lineup", "Pro", "Slot", "Team"]
