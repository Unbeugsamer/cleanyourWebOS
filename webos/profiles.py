"""Exact reference candidates. These entries never control network access or writes."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ReferenceProfile:
    identifier: str
    family: str
    model_year: int
    reference_market: str
    unverified_capabilities: tuple[str, ...]

    def as_dict(self):
        return {
            "id": self.identifier,
            "family": self.family,
            "model_year": self.model_year,
            "reference_market": self.reference_market,
            "capability_evidence": {name: "unverified_on_target" for name in self.unverified_capabilities},
        }


# Add entries per exact model and firmware after review, never by family fallback.
REFERENCE_PROFILES = {
    ("OLED48C43LA", "43.21.96"): ReferenceProfile(
        "lg-oled48c43la-43.21.96", "C4", 2024, "EU", ("hello", "get_sys_info"),
    ),
}
